import pytest
from pathlib import Path


def test_extended_review():
    guide = Path("skills/clin-nav/references/reporting-review.md").read_text("utf8")
    for term in ("E-value", "HR", "RR", "OR", "P value", "rounding",
                 "missing values", "AND", "OR", "time zero", "boundary"):
        assert term in guide
    cases = Path("evals/reporting-review/qa-v1/extended.md").read_text("utf8")
    assert all(cases.count(f"EXT-{i:02}") == 1 for i in range(1, 9))


def test_comparison():
    from scripts.compare_reporting_qa import compare
    rows = [dict(arm=a, case=f"QA-{n:03}", repeat=r, decision="same",
                 correct=True, major_expected=1, major_found=1, proposed=1,
                 supported=1, locations_due=1, located=1, fabricated=0,
                 unavailable_misreported=0, major_false_positive=0)
            for a in "ABC" for n in range(1, 13) for r in range(1, 4)]
    assert compare(rows)["A"]["stable_correct"] == 12
    with pytest.raises(ValueError):
        compare(rows[:-1])
    with pytest.raises(ValueError):
        compare(rows + rows[:1])
    rows[0].update(decision="other", correct=False, major_found=0, proposed=0,
                   supported=0, locations_due=0, located=0)
    result = compare(rows)
    assert result["A"]["stable"] == 11
    assert result["B-A"]["recall"] == pytest.approx(1/36)
    rows[0]["located"] = 1
    with pytest.raises(ValueError):
        compare(rows)
