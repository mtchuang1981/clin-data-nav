"""Synthetic vocabulary regression checks. No production inputs or external connections."""
from collections import Counter
from contextlib import closing
import hashlib
import json
import sqlite3


# Freeze the complete reviewed probe/SQL answer matrix independently of
# runtime agreement. Rebaseline only after reviewing changes to the fixture.
REFERENCE_SHA256 = "e1cb58ef03d35bbdebe4677e87f13695c86e6bf1cfb6474a07ab4e2579337f90"


def fixture():
    """Directed triples. Only active mappings appear in 'maps'."""
    facts = set()
    for i in range(10):
        for prefix in "PSNDV":
            code = f"{prefix}{i}"
            facts.add(("exact", code, code))
            facts.add(("synonym", f"alias-{code}", code))
        facts.update({
            ("synonym", f"shared-{i}", f"S{i}"),
            ("synonym", f"shared-{i}", f"N{i}"),
            ("child", f"P{i}", f"S{i}"),
            ("child", f"P{i}", f"N{i}"),
            ("child", f"S{i}", f"D{i}"),
            ("maps", f"A{i}", f"S{i}"),
            ("maps", f"B{i}", f"S{i}"),
            ("maps", f"B{i}-extra", f"S{i}"),
            ("maps", f"B{i}-extra", f"N{i}"),
            ("value", f"B{i}-extra", f"V{i}"),
            ("expired", f"C{i}-old", f"S{i}"),
            ("replacement", f"C{i}-old", f"C{i}-new"),
            ("maps", f"C{i}-new", f"D{i}"),
        })
        if i % 2 == 0:
            facts.add(("child", f"N{i}", f"D{i}"))
        if i % 3 == 1:
            facts.add(("maps", f"C{i}", f"S{i}"))
        if i % 4 == 2:
            facts.add(("replacement", f"C{i}-old", f"C{i}-alt"))
        if i == 9:
            facts.add(("child", "D9", "P9"))  # Deliberate cycle for termination checks.
    return facts


def probes():
    for i in range(10):
        for prefix in "PSNDV":
            yield "exact", "exact", f"{prefix}{i}"
        for prefix in "PSND":
            yield "synonym", "synonym", f"alias-{prefix}{i}"
        yield "synonym", "synonym", f"shared-{i}"
        for key in (f"A{i}", f"B{i}", f"C{i}-old", f"C{i}-new"):
            yield "mapping", "maps", key
        yield "mapping", "value", f"B{i}-extra"
        for op, prefix in (("desc", "P"), ("desc", "S"), ("desc", "D"),
                           ("anc", "D"), ("anc", "N")):
            yield "hierarchy", op, f"{prefix}{i}"
        for suffix in ("old", "new", "alt"):
            yield "replacement", "replacement", f"C{i}-{suffix}"
        yield "multiple", "maps", f"B{i}-extra"
        for prefix in "SN":
            yield "multiple", "sources", f"{prefix}{i}"
        for site in "ABC":
            yield "site", f"site-{site}", f"S{i}"
        for op in ("exact", "synonym", "maps"):
            yield "unknown", op, f"missing-{i}"


def lookup(facts, op, key):
    if op in ("desc", "anc"):
        seen = {key}
        todo = [key]
        while todo:
            current = todo.pop()
            for relation, start, end in facts:
                if relation != "child":
                    continue
                if op == "anc":
                    start, end = end, start
                if start == current and end not in seen:
                    seen.add(end)
                    todo.append(end)
        return seen - {key}
    if op == "sources" or op.startswith("site-"):
        return {s for rel, s, t in facts if rel == "maps" and t == key
                and (op == "sources" or s.startswith(op[-1]))}
    return {t for rel, s, t in facts if rel == op and s == key}


def reference(db, op, key):
    if op in ("desc", "anc"):
        columns = "src, dst" if op == "desc" else "dst, src"
        rows = db.execute(f"""
            WITH RECURSIVE edges(a,b) AS (
                SELECT {columns} FROM triples WHERE rel='child'
            ), reach(node) AS (
                SELECT ? UNION SELECT b FROM edges JOIN reach ON a=node
            )
            SELECT node FROM reach WHERE node <> ?
        """, (key, key))
    elif op in ("sources", "site-A", "site-B", "site-C"):
        rows = db.execute("""
            SELECT src FROM triples WHERE rel='maps' AND dst=?
            AND (?='sources' OR 'site-' || substr(src,1,1)=?)
        """, (key, op, op))
    else:
        rows = db.execute("SELECT dst FROM triples WHERE rel=? AND src=?", (op, key))
    return {row[0] for row in rows}


def run():
    facts = fixture()
    counts = Counter()
    differences = []
    matrix = []
    seen = set()
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE triples(rel TEXT, src TEXT, dst TEXT)")
        db.executemany("INSERT INTO triples VALUES (?,?,?)", sorted(facts))
        db.execute("PRAGMA query_only=ON")
        for group, op, key in probes():
            if (op, key) in seen:
                raise ValueError("duplicate probe")
            seen.add((op, key))
            counts[group] += 1
            actual = lookup(facts, op, key)
            expected = reference(db, op, key)
            matrix.append((group, op, key, sorted(expected)))
            if actual != expected:
                differences.append(dict(op=op, key=key, missing=sorted(expected - actual),
                                        extra=sorted(actual - expected)))
    required = dict(exact=50, synonym=50, mapping=50, hierarchy=50,
                    replacement=30, multiple=30, site=30, unknown=30)
    digest = hashlib.sha256(json.dumps(sorted(matrix), separators=(",", ":")).encode()).hexdigest()
    return dict(comparisons=len(seen), counts=dict(counts), differences=differences,
                reference_matches=digest == REFERENCE_SHA256,
                coverage_complete=counts == required)


def main():
    result = run()
    print(json.dumps(result, sort_keys=True, indent=2))
    return int(not result["coverage_complete"] or not result["reference_matches"]
               or bool(result["differences"]))


if __name__ == "__main__":
    raise SystemExit(main())
