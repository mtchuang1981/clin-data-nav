"""Compare caller-supplied, redacted records. Never execute or authorize a program."""
import re

_FIELDS = frozenset({
    "accepted_spec", "compiled_spec", "compiled_program", "tested_program",
    "compiler_version", "fixture", "expected_results", "authorization",
})


def validate_pipeline_evidence(payload: object) -> tuple[str, ...]:
    if payload is None:
        return ("pipeline-missing",)
    if type(payload) is not dict or payload.keys() != _FIELDS:
        return ("pipeline-invalid-fields",)
    if any(type(value) is not str for value in payload.values()):
        return ("pipeline-invalid-type",)
    gaps = []
    for name, first, second in (
        ("spec", "accepted_spec", "compiled_spec"),
        ("program", "compiled_program", "tested_program"),
    ):
        if not re.fullmatch("[0-9a-f]{64}", payload[first]) or payload[first] != payload[second]:
            gaps.append(name + "-binding-invalid")
    if payload["compiler_version"].strip().casefold() in {
        "", "-", "?", "unknown", "unverified", "missing", "none", "null",
        "n/a", "tbd", "pending", "待確認", "未知", "未提供", "未確認",
    }:
        gaps.append("compiler-version-missing")
    for field, expected in (("fixture", "passed"), ("expected_results", "passed"),
                            ("authorization", "verified")):
        if payload[field] != expected:
            gaps.append(field + "-unverified")
    return tuple(gaps)
