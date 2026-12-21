"""Offline candidate review. No network, model calls, executable packs or approvals."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import unicodedata

from bounded_json import parse_strict_json, read_bounded_bytes, read_strict_json


SCOPE = ("pack", "version", "site", "vocabulary", "release", "domain")
CHANNELS = ("exact", "normalized", "fulltext", "embedding")
MAX_BYTES = 2 * 1024 * 1024


def require(condition):
    if not condition:
        raise ValueError("invalid or incompatible vocabulary input")


def label(s):
    return (isinstance(s, str) and 0 < len(s) <= 256 and bool(s.strip())
            and s.isprintable())


def normalize(s):
    return " ".join(unicodedata.normalize("NFKC", s).casefold().split())


def unit(values):
    require(isinstance(values, list) and 1 <= len(values) <= 4096)
    require(all(type(x) in (int, float) and abs(x) <= 1e100 for x in values))
    scale = max(map(abs, values))
    require(scale > 0)
    scaled = [x / scale for x in values]
    length = math.hypot(*scaled)
    return [x / length for x in scaled]


def validate(pack):
    require(isinstance(pack, dict) and set(pack) == {"schema", "scope", "model", "entries"})
    require(pack["schema"] == "vocabulary-pack-v1")
    scope = pack["scope"]
    require(isinstance(scope, dict) and set(scope) == set(SCOPE))
    require(all(label(s) and s.strip() == s and s.casefold() != "latest"
                for s in scope.values()))
    model = pack["model"]
    require(model is None or (label(model) and model == model.strip()
                              and model.casefold() != "latest"))
    rows = pack["entries"]
    require(isinstance(rows, list) and 0 < len(rows) <= 10000)
    ids, codes, dimensions = set(), set(), set()
    for row in rows:
        require(isinstance(row, dict) and set(row) == {
            "id", "name", "code", "active", "source", "synonyms", "vector"})
        require(type(row["id"]) is int and row["id"] > 0 and row["id"] not in ids)
        require(all(label(row[k]) for k in ("name", "code", "source")))
        require(row["code"] not in codes and row["code"].strip() == row["code"])
        require(type(row["active"]) is bool)
        require(isinstance(row["synonyms"], list) and len(row["synonyms"]) <= 64
                and all(label(s) for s in row["synonyms"]))
        ids.add(row["id"])
        codes.add(row["code"])
        if row["vector"] is not None:
            require(pack["model"] is not None)
            dimensions.add(len(unit(row["vector"])))
    require(len(dimensions) <= 1)
    return next(iter(dimensions), None)


def load_pack(path, pin, scope):
    data = read_bounded_bytes(path, max_bytes=MAX_BYTES)
    require(hashlib.sha256(data).hexdigest() == pin)
    pack = parse_strict_json(data, max_bytes=MAX_BYTES)
    validate(pack)
    require(pack["scope"] == scope)
    return pack


def request(pack, query, *, embedding=False):
    validate(pack)
    require(type(embedding) is bool)
    require(label(query) and query == query.strip())
    return {"name": "concept_candidate_bundle", "arguments": {
        "query": query, "domain_id": pack["scope"]["domain"],
        "vocabulary_id": pack["scope"]["vocabulary"], "active_only": True,
        "standard_only": False, "include_synonyms": True, "include_normalized": True,
        "include_fulltext": True, "include_embedding": embedding,
        "include_standard_mappings": False, "per_channel_limit": 5, "overall_limit": 20}}


def count(value):
    require(type(value) is int and value >= 0)
    return value


def replay(scope, query, reply, active, warnings):
    """Accept only the decoded result of a scoped, active-only MCP bundle."""
    require(isinstance(reply, dict) and set(reply) == {"scope", "result"}
            and reply["scope"] == scope)
    reply = reply["result"]
    require(isinstance(reply, dict) and reply.get("query") == query.strip())
    require(isinstance(reply.get("constraints"), dict)
            and reply["constraints"].get("active_only") is True
            and reply["constraints"].get("standard_only") is False)
    require(reply.get("constraints") == dict(domain_id=scope["domain"],
            vocabulary_id=scope["vocabulary"], active_only=True,
            standard_only=False, parent_ids=None))
    channels = reply.get("channels")
    require(isinstance(channels, dict) and set(CHANNELS[:3]) <= set(channels) <= set(CHANNELS))
    require(isinstance(reply.get("warnings"), list)
            and all(isinstance(w, str) and w.strip() for w in reply["warnings"]))
    if reply["warnings"]:
        warnings.append("provider_warning")
    if reply.get("truncation") is not None:
        warnings.append("provider_truncated")
    counts = {}
    for name, channel in channels.items():
        require(isinstance(channel, dict) and type(channel.get("available")) is bool)
        if not channel["available"]:
            warnings.append("unavailable:" + name)
        if name == "embedding":
            counts[name] = count(channel.get("returned"))
            require(count(channel.get("requested")) == 5)
            if counts[name] < channel["requested"]:
                warnings.append("short_embedding")
            if count(channel.get("dropped_not_in_vocabulary", 0)):
                warnings.append("dropped_embedding")
        else:
            counts[name] = count(channel.get("count"))
        require(counts[name] <= 5)
        require(channel["available"] or counts[name] == 0)
    union = reply.get("candidate_union")
    require(isinstance(union, list) and len(union) <= 20)
    require(reply.get("status") == ("ok" if union else "no_match"))
    if not union:
        require(not any(counts.values()))
        warnings.append("provider_no_match")
    seen = set()
    for item in union:
        require(isinstance(item, dict))
        cid = item.get("concept_id")
        require(type(cid) is int and cid in active and cid not in seen)
        seen.add(cid)
        require(item.get("concept_code") == active[cid]["code"]
                and item.get("concept_name") == active[cid]["name"]
                and item.get("domain_id") == scope["domain"]
                and item.get("vocabulary_id") == scope["vocabulary"])
        routes = item.get("retrieved_by")
        require(isinstance(routes, list) and routes and all(isinstance(r, str) for r in routes))
        require(len(set(routes)) == len(routes))
        for route in routes:
            require(route in counts and counts[route] > 0)
            counts[route] -= 1
            yield cid, "mcp:" + route
    if any(counts.values()):
        warnings.append("incomplete_union")


def search(pack, query, *, limit=10, vector=None, reply=None, expand=False):
    dimension = validate(pack)
    require(type(expand) is bool)
    require(label(query) and type(limit) is int and 1 <= limit <= 100)
    active = {row["id"]: row for row in pack["entries"] if row["active"]}
    term = normalize(query)
    require(bool(term))
    hits, tried, warnings = {}, [], []

    def add(cid, route):
        row = active[cid]
        hit = hits.setdefault(cid, dict(id=cid, code=row["code"], name=row["name"],
                                        source=row["source"], routes=[]))
        hit["routes"].append(route)
        return hit

    for tier, matches in (
        ("exact", lambda r: query.strip() in (r["code"], r["name"])),
        ("normalized", lambda r: term == normalize(r["name"])),
        ("synonym", lambda r: term in map(normalize, r["synonyms"])),
        ("tokens", lambda r: set(term.split()) <= set(normalize(r["name"]).split())),
    ):
        tried.append(tier)
        for cid, row in sorted(active.items()):
            if matches(row):
                add(cid, tier)
        # Exact spelling and normalized names can identify distinct concepts.
        # Keep both while preserving the higher priority of the exact match.
        if hits and not expand and tier != "exact":
            break

    if reply is not None:
        tried.append("mcp_replay")
        for cid, route in replay(pack["scope"], query, reply, active, warnings):
            add(cid, route)

    if vector is not None:
        require(isinstance(vector, dict) and set(vector) == {"model", "vector", "query", "scope"}
                and vector["query"] == query.strip() and vector["scope"] == pack["scope"]
                and pack["model"] is not None and vector["model"] == pack["model"])
        q = unit(vector["vector"])
        require(dimension is None or len(q) == dimension)
    if vector is not None and (not hits or expand or warnings):
        tried.append("vector")
        scores = []
        for cid, row in active.items():
            if row["vector"] is None:
                continue
            v = unit(row["vector"])
            require(len(q) == len(v))
            score = math.fsum(x * y for x, y in zip(q, v))
            scores.append((score, cid))
        if len(scores) != len(active):
            warnings.append("missing_vectors")
        for score, cid in sorted(scores, key=lambda pair: (-pair[0], pair[1])):
            if score > 0:
                add(cid, "vector")["score"] = min(1.0, score)
    if len(hits) > limit:
        warnings.append("truncated")
    if not hits:
        warnings.append("no_candidates")
    return dict(scope=pack["scope"], query=query.strip(), matched_count=len(hits),
                tried=tried, warnings=warnings,
                vector_model=pack["model"] if "vector" in tried else None,
                candidates=list(hits.values())[:limit], coverage="unconfirmed")


def optional_object(path):
    if path is None:
        return None
    data = read_strict_json(path, max_bytes=MAX_BYTES)
    require(isinstance(data, dict))
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--sha256", required=True)
    for name in SCOPE:
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--query", required=True)
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--expand", action="store_true")
    parser.add_argument("--vector", type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--reply", type=Path)
    modes.add_argument("--request", action="store_true")
    parser.add_argument("--include-embedding", action="store_true")
    args = parser.parse_args()
    try:
        pack = load_pack(args.file, args.sha256, {k: getattr(args, k) for k in SCOPE})
        if args.request:
            require(args.vector is None and not args.expand)
            result = dict(scope=pack["scope"],
                          request=request(pack, args.query, embedding=args.include_embedding))
        else:
            require(not args.include_embedding)
            result = search(pack, args.query, limit=args.limit, expand=args.expand,
                            vector=optional_object(args.vector),
                            reply=optional_object(args.reply))
        result["pack_sha256"] = args.sha256
    except (OSError, ValueError, TypeError, OverflowError):
        print("Vocabulary input rejected. Check scope, digest and evidence.", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
