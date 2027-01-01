"""Pure evidence checks for an implementation specification, never execution permission."""
from dataclasses import dataclass
from pathlib import Path

from bounded_json import read_strict_json
from pipeline_evidence import validate_pipeline_evidence

_PATH = Path(__file__).resolve().parents[1] / "references/execution-contract.json"
MATURITIES = ("conceptual", "dictionary-specified", "parameterized", "executable", "validated")


def _load_levels():
    data = read_strict_json(_PATH, max_bytes=4096)
    if data.keys() != {"contract_id", "levels"} or data["contract_id"] != "execution-v1":
        raise ValueError("invalid execution contract")
    levels = data["levels"]
    if tuple(level for level, _ in levels) != MATURITIES:
        raise ValueError("invalid maturity order")
    fields = [key for _, keys in levels for key in keys]
    if len(fields) != len(set(fields)) or any(not keys for _, keys in levels):
        raise ValueError("invalid maturity requirements")
    return tuple((level, tuple(keys)) for level, keys in levels)


LEVELS = _load_levels()
FIELDS = frozenset(key for _, keys in LEVELS for key in keys)


@dataclass(frozen=True)
class GateAssessment:
    maximum_supported_maturity: str | None
    decision: str
    specification_only: bool
    gaps: tuple[str, ...]


def assess_execution_gate(requested_maturity: str, evidence: dict, *,
                          governed: bool | None, pipeline=None) -> GateAssessment:
    """Require explicit routing. Missing facts are unknown, never waived."""
    if (type(evidence) is not dict or not evidence.keys() <= FIELDS
            or (governed is not None and type(governed) is not bool)
            or (not governed and pipeline is not None)
            or any(type(v) is not str or v not in ("verified", "failed", "unknown")
                   for v in evidence.values())):
        return GateAssessment(None, "blocked", True, ("invalid-evidence",))
    maximum = None
    gaps = []
    for level, keys in LEVELS:
        for key in keys:
            status = evidence.get(key, "unknown")
            if status != "verified":
                gaps.append(f"{key}-{status}")
        if level == "executable":
            if governed is None:
                gaps.append("pipeline-route-unknown")
            elif governed:
                gaps.extend(validate_pipeline_evidence(pipeline))
        if not gaps:
            maximum = level
    if requested_maturity not in MATURITIES:
        gaps.append("invalid-maturity")
        supported = False
    else:
        supported = maximum is not None and MATURITIES.index(requested_maturity) <= MATURITIES.index(maximum)
    restricted = not supported or requested_maturity not in ("executable", "validated")
    return GateAssessment(maximum, "supported" if supported else "blocked", restricted, tuple(gaps))
