import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/clin-nav/scripts/vocabulary_search.py"
DATA = ROOT / "evals/feasibility-consultation"


@pytest.fixture
def vs(monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    import vocabulary_search
    return vocabulary_search


def pack():
    return json.loads((DATA / "synthetic-pack.json").read_text("utf8"))


def bundle():
    return json.loads((DATA / "synthetic-bundle.json").read_text("utf8"))


def test_tiers_and_limits(vs):
    p = pack()
    for query, tier in [("S", "exact"), ("  ALPHA   scan ", "normalized"),
                        ("first exam", "synonym"), ("alpha", "tokens")]:
        result = vs.search(p, query)
        assert result["candidates"][0]["routes"] == [tier]
        assert result["coverage"] == "unconfirmed"
    assert vs.search(p, "shared", limit=1)["warnings"] == ["truncated"]
    assert vs.search(p, "absent")["candidates"] == []
    assert vs.search(p, "retired")["candidates"] == []
    assert len(vs.search(p, "shared")["candidates"]) == 2


def test_vectors(vs):
    q = {"model": "synthetic-v1", "vector": [1, 0], "query": "unknown", "scope": pack()["scope"]}
    result = vs.search(pack(), "unknown", vector=q)
    assert [x["code"] for x in result["candidates"]] == ["S", "N"]
    assert result["candidates"][0]["score"] == 1
    assert "vector" not in vs.search(pack(), "S", vector=dict(q, query="S"))["tried"]
    for bad in ([0, 0], [1], [True, 0], [1, float("nan")]):
        with pytest.raises(ValueError):
            vs.search(pack(), "unknown", vector=dict(q, vector=bad))
    with pytest.raises(ValueError):
        vs.search(pack(), "unknown", vector=dict(q, model="other"))


def test_replay_and_recovery(vs):
    p, b = pack(), bundle()
    v = json.loads((DATA / "synthetic-vector.json").read_text("utf8"))
    result = vs.search(p, "alpha", reply=b, vector=v)
    assert "short_embedding" in result["warnings"]
    assert "vector" in result["tried"]
    assert {c["code"] for c in result["candidates"]} == {"S", "N"}
    assert "mcp:exact" in result["candidates"][0]["routes"]
    assert vs.request(p, "alpha")["arguments"]["standard_only"] is False
    for key, value in [("query", "other"), ("status", "error"), ("channels", {})]:
        with pytest.raises(ValueError):
            vs.search(p, "alpha", reply=dict(b, result=dict(b["result"], **{key: value})))
    b["result"]["candidate_union"][0]["concept_id"] = 999
    with pytest.raises(ValueError):
        vs.search(p, "alpha", reply=b)


def test_scope_and_pin(vs, tmp_path):
    p = pack()
    scope = p["scope"]
    path = tmp_path / "pack.json"
    path.write_text(json.dumps(p), encoding="utf8")
    pin = hashlib.sha256(path.read_bytes()).hexdigest()
    assert vs.load_pack(path, pin, scope) == p
    for key in scope:
        with pytest.raises(ValueError):
            vs.load_pack(path, pin, dict(scope, **{key: "other"}))
    with pytest.raises(ValueError):
        vs.load_pack(path, "0" * 64, scope)
    for bad in [dict(p, command="ignored"), dict(p, entries=p["entries"] * 2)]:
        with pytest.raises(ValueError):
            vs.search(bad, "S")


def test_cli_fails_closed():
    path = DATA / "synthetic-pack.json"
    cmd = [sys.executable, str(SCRIPT), str(path), "--query", "alpha"]
    for name, value in pack()["scope"].items():
        cmd.extend(["--" + name, value])
    pin = hashlib.sha256(path.read_bytes()).hexdigest()
    ok = subprocess.run(cmd + ["--sha256", pin], capture_output=True, check=True)
    assert json.loads(ok.stdout)["candidates"][0]["code"] == "S"
    bad = subprocess.run(cmd + ["--sha256", "0" * 64], capture_output=True)
    assert bad.returncode == 2 and not bad.stdout
    exported = subprocess.run(cmd + ["--sha256", pin, "--request"], capture_output=True, check=True)
    request = json.loads(exported.stdout)["request"]
    assert set(request) == {"name", "arguments"}
    assert request["arguments"]["include_embedding"] is False
    replay = subprocess.run(cmd + ["--sha256", pin, "--reply", str(DATA / "synthetic-bundle.json"),
                                   "--vector", str(DATA / "synthetic-vector.json")],
                            capture_output=True, check=True)
    assert [item["code"] for item in json.loads(replay.stdout)["candidates"]] == ["S", "N"]


def test_replay_binding_and_unavailable(vs):
    p, b = pack(), bundle()
    for key in ("site", "release"):
        bad = dict(b, scope=dict(b["scope"], **{key: "other"}))
        with pytest.raises(ValueError):
            vs.search(p, "alpha", reply=bad)
    body = b["result"]
    body["constraints"]["active_only"] = 1
    with pytest.raises(ValueError):
        vs.search(p, "alpha", reply=b)
    body["constraints"]["active_only"] = True
    body["truncation"] = {"returned": 1, "total": 3}
    body["channels"]["embedding"].update(available=False, returned=0)
    body["candidate_union"][0]["retrieved_by"].remove("embedding")
    warnings = vs.search(p, "alpha", reply=b)["warnings"]
    assert {"provider_truncated", "unavailable:embedding"} <= set(warnings)


def test_lexical_only_and_ties(vs):
    p = pack()
    p["entries"][1]["vector"] = [1, 0]
    p["entries"].reverse()
    v = {"model": p["model"], "vector": [1, 0], "query": "xx", "scope": p["scope"]}
    assert [r["code"] for r in vs.search(p, "xx", vector=v)["candidates"]] == ["S", "N"]
    p["model"] = None
    for row in p["entries"]:
        row["vector"] = None
    assert vs.search(p, "first exam")["candidates"][0]["code"] == "S"
    assert vs.search(p, "S", expand=True)["candidates"][0]["code"] == "S"
    assert vs.search(p, "absent")["warnings"] == ["no_candidates"]


def test_skill_describes_tiers_and_provenance():
    guide = (ROOT / "skills/clin-nav/references/feasibility-consultation.md").read_text("utf8")
    for term in ("vocabulary_search.py", "concept_candidate_bundle", "short_embedding",
                 "knowledge pack", "cosine", "unconfirmed",
                 "before using even a synonym list from another site"):
        assert term in " ".join(guide.split())


def test_vector_binding(vs):
    p = pack()
    v = {"model": p["model"], "vector": [1, 0], "query": "other", "scope": p["scope"]}
    with pytest.raises(ValueError):
        vs.search(p, "absent", vector=v)
    assert "vector" in vs.search(p, "other", vector=v, expand=True)["tried"]
    v["scope"] = dict(p["scope"], site="other")
    with pytest.raises(ValueError):
        vs.search(p, "absent", vector=dict(v, query="absent"))


@pytest.mark.parametrize("option", ["--reply", "--vector"])
@pytest.mark.parametrize("raw", [b"null", b'{"scope":1,"scope":2}', b"[]", None],
                         ids=["null", "duplicate", "list", "oversize"])
def test_explicit_invalid_input_has_no_results(tmp_path, option, raw):
    path = DATA / "synthetic-pack.json"
    bad = tmp_path / "invalid.json"
    bad.write_bytes(raw if raw is not None else b" " * (2**21 + 1))
    cmd = [sys.executable, str(SCRIPT), str(path), "--query", "alpha",
           "--sha256", hashlib.sha256(path.read_bytes()).hexdigest(), option, str(bad)]
    for key, value in pack()["scope"].items():
        cmd.extend(["--" + key, value])
    result = subprocess.run(cmd, capture_output=True)
    assert result.returncode == 2 and not result.stdout
    assert b"Traceback" not in result.stderr


def test_unused_vector_still_checked(vs):
    v = json.loads((DATA / "synthetic-vector.json").read_text("utf8"))
    with pytest.raises(ValueError):
        vs.search(pack(), "alpha", vector=dict(v, vector=[1]))


def test_extreme_scale_cosine(vs):
    assert vs.unit([5e-324, 5e-324]) == pytest.approx([2 ** -0.5] * 2)


@pytest.mark.parametrize("case", ["wrong_name", "no_match_with_hits", "bad_warning",
                                  "over_limit", "inactive", "duplicate", "zero_requested"])
def test_inconsistent_replay(vs, case):
    b = bundle()
    r = b["result"]
    item = r["candidate_union"][0]
    if case == "wrong_name":
        item["concept_name"] = "other scan"
    elif case == "no_match_with_hits":
        r.update(candidate_union=[], status="no_match")
    elif case == "bad_warning":
        r["warnings"] = [{}]
    elif case == "over_limit":
        r["channels"]["exact"]["count"] = 6
    elif case == "inactive":
        item.update(concept_id=103, concept_code="O", concept_name="retired")
    elif case == "duplicate":
        r["candidate_union"].append(item)
    else:
        r["channels"]["embedding"]["requested"] = 0
    with pytest.raises(ValueError):
        vs.search(pack(), "alpha", reply=b)


def test_ambiguous_first_tier_and_cutoff(vs):
    p = pack()
    p["entries"][1]["name"] = "ALPHA SCAN"
    out = vs.search(p, "alpha scan", limit=1)
    assert "truncated" in out["warnings"]
    assert out["matched_count"] == 2
    assert out["query"] == "alpha scan"


def test_replay_no_match_visible_even_with_local_hit(vs):
    b = bundle()
    b["result"].update(status="no_match", candidate_union=[], warnings=[],
                       channels={k: dict(available=True, count=0)
                                 for k in ("exact", "normalized", "fulltext")})
    out = vs.search(pack(), "alpha", reply=b)
    assert out["candidates"] and "provider_no_match" in out["warnings"]


def test_pinned_model_and_flags(vs):
    p = pack()
    with pytest.raises(ValueError):
        vs.search(dict(p, model="latest"), "S")
    with pytest.raises(ValueError):
        vs.request(p, "alpha", embedding="false")
    with pytest.raises(ValueError):
        vs.search(p, "S", expand="false")


def test_packaged_search_replay(tmp_path):
    from scripts.package_skill import build_package
    from zipfile import ZipFile
    archive = build_package(ROOT / "skills/clin-nav", tmp_path / "dist").archive
    with ZipFile(archive) as z:
        for f in ("scripts/vocabulary_search.py", "scripts/bounded_json.py"):
            z.extract(f, tmp_path)
    path = DATA / "synthetic-pack.json"
    pin = hashlib.sha256(path.read_bytes()).hexdigest()
    assert pin in (DATA / "vocabulary-review.md").read_text("utf8")
    cmd = [sys.executable, "-B", str(tmp_path / "scripts/vocabulary_search.py"),
           str(path), "--query", "alpha", "--sha256", pin,
           "--reply", str(DATA / "synthetic-bundle.json"),
           "--vector", str(DATA / "synthetic-vector.json")]
    for key, value in pack()["scope"].items():
        cmd.extend(["--" + key, value])
    run = subprocess.run(cmd, cwd=tmp_path, capture_output=True, check=True)
    result = json.loads(run.stdout)
    assert result["matched_count"] == 2 and result["coverage"] == "unconfirmed"
    assert "short_embedding" in result["warnings"]
    assert [row["code"] for row in result["candidates"]] == ["S", "N"]
