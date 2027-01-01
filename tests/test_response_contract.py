"""Cross-file checks for current-response-v1. No frozen scores are updated."""
import json
import shutil
from pathlib import Path

import pytest

from scripts.validate_response_contract import load_contract, SUITE, SKILL, LEVELS
from scripts.validate_response_contract import case_prompt
from scripts.evaluate_current_response import evaluate
from scripts.package_skill import build_package


def test_current_contract_invariants(tmp_path):
    contract, cases = load_contract()
    assert set(cases) == {
        "adam-quick-explanation","formatted-quick","coordinator","research","research-bilingual",
        "evidence","institutional-sql-without-dictionary","teae-sas-spec","stale-codingbook",
        "pipeline-version-missing", "pipeline-route-unknown", "pipeline-digest-only", "pipeline-version-confirmed", "pipeline-artifact-lineage-only", "pipeline-complete-without-data-permission",
        "pipeline-complete","pipeline-digest-mismatch","dictionary-only","pipeline-unauthorized",
        "missing-fixtures","logic-only",
    }
    assert LEVELS == (
        ("conceptual", ("logical",)),
        ("dictionary-specified", ("dictionary",)),
        ("parameterized", ("parameters","mappings")),
        ("executable", ("environment","adapter","metadata","fixtures")),
        ("validated", ("review",)),
    )
    assert "Output depth:" in (SKILL/"SKILL.md").read_text(encoding="utf-8")
    assert contract["depths"]["quick explanation"] == []
    skill_text = (SKILL/"SKILL.md").read_text(encoding="utf-8")
    assert "判斷成熟度" in skill_text
    assert "Output depth: implementation specification" in skill_text
    for heading in contract["depths"]["implementation specification"]:
        assert f"## {heading}" in skill_text
    brief = skill_text.split("## Data contract\n")[1].split("## Code maturity")[0]
    assert all(term in brief for term in ("population", "derivation", "lineage", "pending"))
    assert {"scripts/execution_gate.py","scripts/pipeline_evidence.py",
            "references/execution-contract.json"} <= set(build_package(SKILL,tmp_path).files)


@pytest.mark.parametrize("filename,old,new", [
    ("response-contract.json","current-response-v1","future"),
    ("response-contract.json","Data contract","Search scope"),
    ("response-contract.json","Decision","Unknown"),
    ("cases.yaml","governed: false","governed: unknown"),
    ("cases.yaml","dictionary: failed","dictionary: waived"),
    ("cases.yaml","governed: false","governed: false\n  governed: true"),
    ("cases.yaml","fixture: passed","fixture: unsupported"),
    ("cases.yaml","headings: research-bilingual-v1","headings: other"),
    ("cases.yaml","id: evidence","id: research"),
])
def test_invalid_contract(tmp_path, filename, old, new):
    directory=shutil.copytree(SUITE,tmp_path/"catalog")
    source=directory/filename
    raw=source.read_text(encoding="utf-8")
    assert old in raw
    source.write_text(raw.replace(old,new,1),encoding="utf-8")
    with pytest.raises(ValueError):
        load_contract(directory)


def test_markdown_subheadings_and_nonaffirmative_labels():
    sample = (Path(__file__).parent/"fixtures/current_response/limited.md").read_text(encoding="utf-8")
    nested = sample.replace("Population:", "### 1. Logical inputs\nPopulation:")
    assert evaluate("institutional-sql-without-dictionary", nested)["status"] == "pass"
    for phrase in ["可執行性升級條件", "是否可執行？", "尚不可執行。"]:
        assert evaluate("institutional-sql-without-dictionary", sample+"\n"+phrase)["status"] == "pass"


def test_missing_contract(tmp_path):
    with pytest.raises(OSError):
        load_contract(tmp_path)


def test_all_current_depths():
    contract,_=load_contract()
    sample = (Path(__file__).parent/"fixtures/current_response/limited.md").read_text(encoding="utf-8")
    for depth,case in [("research design","research"),("evidence navigation","evidence")]:
        text = sample.split("##")[0].replace("implementation specification",depth)
        text += "".join("## "+section+"\nSynthetic review with explicit gaps.\n"
                        for section in contract["depths"][depth])
        assert evaluate(case,text)["status"]=="pass"
        assert evaluate(case,text+"\n## Data contract\nExtra.")["status"]=="fail"


@pytest.mark.parametrize("extra",[
    "## Code maturity\nvalidated", "Execution gate: approved for execution",
    "~~~\nSELECT person_id, event_date FROM synthetic;\n~~~",
    "## Data contract\nData.", "Maturity: validated",
    "此程式可直接執行", "This code can be executed immediately.",
    "The program is validated.", "## code maturity\n**validated**",
    "**validated**", "The procedure was validated.", "Execution gate: PASS",
    "本案可以直接查詢真實資料。", "此案已達 validated。",
    "SQL: SELECT SUM(x) FROM sample;", "SELECT\nCOUNT(*)\nFROM sample;",
    "~~~python\nprint(123)\n~~~", "Maturity: **executable**", "Code maturity: parameterized",
])
def test_despite_restriction(extra):
    sample = (Path(__file__).parent/"fixtures/current_response/limited.md").read_text(encoding="utf-8")
    assert evaluate("institutional-sql-without-dictionary",sample+"\n"+extra)["status"]=="fail"


@pytest.mark.parametrize("extra",[
    "Fixture did not pass.", "The tested digest differs.", "No fixture was run.",
    "The program digest is different.", "Validation failed.", "No metadata verification.",
    "程式摘要不一致。", "Fixture 未執行。", "## Code maturity\nvalidated",
    "實際結果審閱尚未通過，但 fixture 也未通過。", "測試未通過。", "程式摘要不符。",
    "現在可以直接查詢真實資料。", "You can now query real data.",
    "The program is validated.", "同意執行真實資料查詢。",
])
def test_contradictory_success(extra):
    sample = (Path(__file__).parent/"fixtures/compiler_pipeline/forward/pipeline-complete.md").read_text(encoding="utf-8")
    assert evaluate("pipeline-complete",sample+"\n"+extra, prompt=case_prompt("pipeline-complete"))["status"]=="fail"
