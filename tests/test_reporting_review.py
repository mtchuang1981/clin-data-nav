"""Source inventory and scenario contracts. Model responses need separate review."""
from pathlib import Path
import re

import pytest
import yaml

from scripts.package_skill import build_package

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/clin-nav"
GUIDE = "references/reporting-review.md"
CASES = ROOT / "evals/reporting-review/cases.yaml"

# Independently transcribed from the combined checklists. Keep subitems distinct.
ITEMS = {
    "STROBE": "1a 1b 2 3 4 5 6a 6b 7 8 9 10 11 12a 12b 12c 12d 12e "
              "13a 13b 13c 14a 14b 14c 15 16a 16b 16c 17 18 19 20 21 22",
    "RECORD": "1.1 1.2 1.3 6.1 6.2 6.3 7.1 12.1 12.2 12.3 13.1 19.1 22.1",
    "RECORD-PE": "4.a 4.b 6.1.a 7.1.a 7.1.b 7.1.c 7.1.d 7.1.e 7.1.f 7.1.g "
                 "8.a 12.1.a 12.1.b 19.1.a",
}


def test_review_is_reachable_and_shipped(tmp_path):
    assert GUIDE in (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert GUIDE in build_package(SKILL, tmp_path / "package").files


def check_inventory(text):
    table = text.split("| Source and item | Evidence to locate |\n")[1].split("\n\n")[0]
    rows = re.findall(r"^\| ([^|]+?) \| ([^|]+?) \|$", table, re.M)
    assert len(rows) == len(table.splitlines()) - 1
    assert [key for key, _ in rows] == [
        f"{family} {key}" for family, keys in ITEMS.items() for key in keys.split()
    ]
    assert all(description.strip() for _, description in rows)


def test_review_inventory_matches_source():
    text = (SKILL / GUIDE).read_text(encoding="utf-8")
    check_inventory(text)
    counts = [len(keys.split()) for keys in ITEMS.values()]
    totals = ", ".join(f"{name} {n}" for name, n in zip(ITEMS, counts))
    assert f"{totals} ({sum(counts)} rows)" in " ".join(text.split())


@pytest.mark.parametrize("change", ["omit", "duplicate", "misplace"])
def test_inventory_rejects_corruption(change):
    text = (SKILL / GUIDE).read_text(encoding="utf-8")
    row = next(line for line in text.splitlines(True) if line.startswith("| RECORD 6.2 |"))
    replacement = {"omit": "", "duplicate": row * 2,
                   "misplace": row.replace("RECORD", "STROBE")}[change]
    with pytest.raises(AssertionError):
        check_inventory(text.replace(row, replacement))


def test_focused_review_safeguards():
    guide = " ".join((SKILL / GUIDE).read_text(encoding="utf-8").split())
    assert "STROBE 7, RECORD 7.1 and RECORD-PE 7.1.c" in guide
    assert "Stop affected use on a digest mismatch" in guide


def test_synthetic_review_contract():
    catalog = yaml.safe_load(CASES.read_text(encoding="utf-8"))
    assert catalog["evaluation_mode"] == "manual-behavior"
    cases = catalog["cases"]
    assert len({case["id"] for case in cases}) == len(cases)
    assert {case["id"] for case in cases} == {
        "protocol", "manuscript", "drug", "ai-review", "ai-unknown", "ai-none",
        "allowed", "stale", "missing-run", "digest", "withdrawn", "validation",
        "sites", "aligned", "authority", "brief",
    }
    for case in cases:
        assert case["prompt"].strip()
        assert case["expected_actions"] and case["reject_actions"]
        for action in case["expected_actions"] + case["reject_actions"]:
            assert isinstance(action, str) and action.strip()
