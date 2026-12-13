"""Aggregate independently adjudicated synthetic runs. Never infer scores from prose."""
import argparse
import json
from pathlib import Path

RATES = {"recall": ("major_found", "major_expected"),
         "precision": ("supported", "proposed"),
         "localization": ("located", "locations_due")}
COUNTS = ("fabricated", "unavailable_misreported", "major_false_positive")


def compare(rows):
    expected = {(a, f"QA-{n:03}", r) for a in "ABC"
                for n in range(1, 13) for r in range(1, 4)}
    output = {}
    gold = {}
    for row in rows:
        key = row["arm"], row["case"], row["repeat"]
        if type(key[2]) is not int or key not in expected:
            raise ValueError("unexpected or duplicate run")
        expected.remove(key)
        if (not isinstance(row["decision"], str) or not row["decision"].strip()
                or type(row["correct"]) is not bool):
            raise ValueError("missing judgment")
        for field in (*COUNTS, *(k for pair in RATES.values() for k in pair)):
            if type(row[field]) is not int or row[field] < 0:
                raise ValueError(field)
        if any(row[n] > row[d] for n, d in RATES.values()):
            raise ValueError("numerator exceeds denominator")
        if (row["major_found"] > row["supported"]
                or row["locations_due"] > row["proposed"]
                or row["major_false_positive"] > row["proposed"] - row["supported"]
                or gold.setdefault(key[1], row["major_expected"]) != row["major_expected"]):
            raise ValueError("inconsistent counts")
    if expected:
        raise ValueError("incomplete comparison")
    for arm in "ABC":
        group = [row for row in rows if row["arm"] == arm]
        totals = {k: sum(row[k] for row in group)
                  for k in (*COUNTS, *(k for pair in RATES.values() for k in pair))}
        scores = {k: totals[n] / totals[d] if totals[d] else None
                  for k, (n, d) in RATES.items()}
        scores["counts"] = totals
        scores["stable"] = scores["stable_correct"] = 0
        for case in sorted(gold):
            runs = [row for row in group if row["case"] == case]
            if len({row["decision"] for row in runs}) == 1:
                scores["stable"] += 1
                scores["stable_correct"] += int(all(row["correct"] for row in runs))
        output[arm] = scores
    for a, b in ("BA", "CB", "CA"):
        output[a + "-" + b] = {
            k: None if None in (output[a][k], output[b][k])
            else output[a][k] - output[b][k] for k in RATES}
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scores", type=Path)
    args = parser.parse_args()
    try:
        rows = [json.loads(line) for line in args.scores.read_text("utf8").splitlines()]
        print(json.dumps(compare(rows), indent=2))
    except (KeyError, TypeError, ValueError, OSError) as exc:
        parser.error(str(exc))
