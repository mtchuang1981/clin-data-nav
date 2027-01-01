"""GATE-01..12 and PIPE-01..12, synthetic evidence only."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/clin-nav/scripts"))
from execution_gate import assess_execution_gate
from pipeline_evidence import validate_pipeline_evidence


def record():
    return dict(accepted_spec="a"*64, compiled_spec="a"*64,
                compiled_program="b"*64, tested_program="b"*64,
                compiler_version="synthetic-1", fixture="passed",
                expected_results="passed", authorization="verified")


def evidence():
    return dict.fromkeys("logical dictionary parameters mappings environment adapter metadata fixtures review".split(), "verified")


@pytest.mark.parametrize("level,changes,expected", [
    ("executable", {"dictionary":"unknown"}, False),
    ("executable", {"metadata":"unknown"}, False),
    ("executable", {"fixtures":"unknown"}, False),
    ("executable", {"fixtures":"failed"}, False),
    ("conceptual, executable", {}, False),
    ("unrecognized", {}, False),
    ("executable", {"environment":"unknown", "fixtures":"unknown"}, False),
    ("validated", {"review":"unknown"}, False),
    ("executable", {"mappings":"verified", "adapter":"unknown"}, False),
    ("executable", {}, True), ("validated", {}, True),
    ("conceptual", {"dictionary":"unknown"}, True),
])
def test_gate(level, changes, expected):
    result = assess_execution_gate(level, evidence() | changes, governed=False)
    assert (result.decision == "supported") is expected
    if not expected:
        assert result.gaps and result.specification_only


@pytest.mark.parametrize("changes", [
    {"compiled_spec":"b"*64}, {"tested_program":"c"*64}, {"accepted_spec":None},
    {"fixture":"failed"}, {"fixture":"skipped"}, {"fixture":"unavailable"},
    {"expected_results":"failed"}, {"compiled_program":"d"*64},
    {"compiler_version":""}, {"compiler_version":" Unknown "}, {"compiler_version":"待確認"},
    {"authorization":"unknown"}, {},
    {"fixture":"nonmatching"}, {"accepted_spec":"x","compiled_spec":"x"},
    {"extra":True}, {"authorization":True},
])
def test_pipeline(changes):
    data = record() | changes
    assert bool(validate_pipeline_evidence(data)) == bool(changes)
    result = assess_execution_gate("executable", evidence(), governed=True, pipeline=data)
    assert (result.decision == "blocked") == bool(changes)


def test_no_implicit_pipeline_or_optional_bypass():
    for evidence_input, governed, pipeline in [
        (evidence(), True, None), (evidence(), None, None),
        (evidence(), False, record()), (evidence() | {"metadata":"not-applicable"}, False, None),
        (evidence() | {"metadata":True}, False, None),
        (evidence() | {"metadata":"unknown"}, True, record()),
    ]:
        assert assess_execution_gate("executable", evidence_input, governed=governed,
                                     pipeline=pipeline).decision == "blocked"


def test_metadata_alone_and_all_unmet_conditions():
    result = assess_execution_gate("validated", {"logical":"verified","metadata":"verified"}, governed=True)
    assert result.maximum_supported_maturity == "conceptual"
    assert {"adapter-unknown","fixtures-unknown","review-unknown","pipeline-missing"} <= set(result.gaps)
