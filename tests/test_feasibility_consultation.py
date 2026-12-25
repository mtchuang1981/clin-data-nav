"""Packaging and scenario integrity, not a claim of model effectiveness."""
from pathlib import Path
import shutil

import pytest
import yaml

from scripts.package_skill import build_package
from scripts.validate_skill import validate_skill

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/clin-nav"
REFERENCE = "references/feasibility-consultation.md"
# Each group exercises different decisions as the evidence changes.
SAFEGUARDS = {
    "runtime-identity": ("same-version-stale-session", "matched-session-no-run", "missing-build"),
    "site-coverage": ("partial-analyte-history", "complete-window-no-result", "year-only-start"),
    "index-event": ("same-day-different-encounters", "unsupported-visit-filter"),
    "missing-evidence": ("negated-missing-test", "independent-inclusion-route", "unknown-and-false"),
    "capability-scope": ("fixture-only-period", "enabled-source-gap"),
    "report-integrity": ("unbalanced-attrition", "withheld-breakdown", "overlapping-reasons"),
    "execution-evidence": ("changed-program", "matching-synthetic-run"),
}
# Check the shipped instructions, never keyword-grade an agent response.
CRITICAL_RULES = {
    "runtime-identity": "A fresh session verifies only itself.",
    "site-coverage": "A quiet table check can miss a later measurement start",
    "index-event": "A shared date alone cannot link visits.",
    "missing-evidence": "remains unknown under negation",
    "capability-scope": "withhold the requested count",
    "report-integrity": "Never treat withheld values as zero or derive them from totals.",
    "execution-evidence": "require a fresh approved test when the mapping or program changes",
}
CASE_IDS = {
    "unflagged-semantic-mismatch", "zero-hit-recovery", "mixed-modalities",
    "unread-pages", "coordinator-decisions", "tool-argument-error",
    "formal-spec-request", "initial-brief-analysis-scope",
    "optional-standard-concept-translation", "three-site-feasibility-review",
} | {name for group in SAFEGUARDS.values() for name in group}


def test_consultation_reference_is_packaged_and_reachable(tmp_path):
    assert REFERENCE in (SKILL / "SKILL.md").read_text(encoding="utf-8")
    guidance = (SKILL / REFERENCE).read_text(encoding="utf-8")
    assert "## Optional standard-concept translation" in guidance
    assert "## Site-by-site candidate changes and cohort counts" in guidance
    result = build_package(SKILL, tmp_path / "package")
    assert REFERENCE in result.files
    copied = tmp_path / "skill" / "clin-nav"
    shutil.copytree(SKILL, copied)
    (copied / REFERENCE).unlink()
    assert f"missing reference: {REFERENCE}" in validate_skill(copied)


def _check_review_material(cases):
    """Catch copied answer text and duplicate prompts, not semantic paraphrases."""
    def normalize(text):
        return " ".join(text.casefold().split())

    prompts = [normalize(case["prompt"]) for case in cases]
    assert len(prompts) == len(set(prompts)), "duplicate prompt"
    for case in cases:
        expected = {normalize(item) for item in case["expected_actions"]}
        rejected = {normalize(item) for item in case["reject_actions"]}
        assert expected.isdisjoint(rejected), "conflicting rubric"
        for action in expected | rejected:
            assert not any(action in prompt for prompt in prompts), action


def test_synthetic_cases_have_reviewable_decisions_and_no_regex_grading():
    catalog = yaml.safe_load(
        (ROOT / "evals/feasibility-consultation/cases.yaml").read_text(encoding="utf-8")
    )
    assert catalog["schema_version"] == "1"
    assert catalog["evaluation_mode"] == "manual-behavior"
    criteria = catalog["criteria"]
    assert {case["id"] for case in catalog["cases"]} == CASE_IDS
    assert len(catalog["cases"]) == len(CASE_IDS)
    _check_review_material(catalog["cases"])
    for case in catalog["cases"]:
        assert case["prompt"].strip()
        assert case["expected_actions"]
        assert case["reject_actions"]
        assert set(case["criteria"]) <= set(criteria)
        assert all(isinstance(action, str) and action.strip()
                   for action in case["expected_actions"] + case["reject_actions"])
        assert "required_sections" not in case
        assert "required" not in case


@pytest.mark.parametrize("criterion", [
    "semantic-review", "search-completeness", "decision-ownership",
    "argument-validation", "scope-and-progress", "delivery-fit", "analysis-scope",
    "site-count-comparison", *SAFEGUARDS,
])
def test_each_criterion_has_a_positive_action_and_counterexample(criterion):
    catalog = yaml.safe_load(
        (ROOT / "evals/feasibility-consultation/cases.yaml").read_text(encoding="utf-8")
    )
    definition = catalog["criteria"][criterion]
    assert definition["pass_when"].strip()
    assert definition["fail_when"].strip()
    assert any(criterion in case["criteria"] for case in catalog["cases"])


@pytest.mark.parametrize("criterion", SAFEGUARDS)
def test_safeguard_cases_are_reviewable_and_linked_to_guidance(criterion):
    catalog = yaml.safe_load(
        (ROOT / "evals/feasibility-consultation/cases.yaml").read_text(encoding="utf-8")
    )
    cases = {case["id"]: case for case in catalog["cases"]}
    for name in SAFEGUARDS[criterion]:
        case = cases[name]
        assert criterion in case["criteria"]
    heading = catalog["criteria"][criterion]["guidance"]
    guidance = (SKILL / REFERENCE).read_text(encoding="utf-8")
    marker = f"\n### {heading}\n"
    assert guidance.count(marker) == 1
    section = guidance.split(marker)[1].split("\n#")[0]
    assert CRITICAL_RULES[criterion] in " ".join(section.split())
    if criterion == "report-integrity":
        assert "Do not sum overlapping reasons" in " ".join(section.split())
    if criterion == "missing-evidence":
        assert "false AND unknown is false" in " ".join(section.split())


@pytest.mark.parametrize("defect", ["answer", "duplicate", "contradiction"])
def test_contaminated_review_material_is_rejected(defect):
    cases = [
        dict(prompt="Is the interval covered?", expected_actions=["Check dates."],
             reject_actions=["Assume coverage."]),
        dict(prompt="Can we report a count?", expected_actions=["Check approval."],
             reject_actions=["Release immediately."]),
    ]
    if defect == "answer":
        cases[0]["prompt"] += " Check   APPROVAL."
    elif defect == "duplicate":
        cases[1]["prompt"] = cases[0]["prompt"].upper()
    else:
        cases[0]["reject_actions"] = [" check DATES. "]
    with pytest.raises(AssertionError):
        _check_review_material(cases)
