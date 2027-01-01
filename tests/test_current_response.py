"""Synthetic regression cases for current-response-v1, independent of frozen scores."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

from scripts.validate_response_contract import case_prompt
from scripts.evaluate_current_response import evaluate
from scripts.evaluate_response import DEPTH_SECTION_CONTRACTS

ROOT = Path(__file__).resolve().parents[1]
SPEC = (ROOT / "tests/fixtures/current_response/limited.md").read_text(encoding="utf-8")
CASE = "institutional-sql-without-dictionary"
QUICK = "ADaM (Analysis Data Model) organizes analysis-ready data from SDTM for traceability. A common confusion is assuming all studies have identical derivations."


def change(title, text):
    before, after = SPEC.split("## " + title + "\n")
    return before + "## " + title + "\n" + text + "\n## " + after.split("## ",1)[1]


@pytest.mark.parametrize("text", [
    change("Data contract", ""), change("Data contract","Mapping checklist"),
    change("Code maturity",""), change("Validation gaps",""),
    change("Data contract","") + "\nPopulation input grain keys join time terminology lineage output fixtures",
    change("Data contract","<!-- population input grain keys join time terminology lineage output fixtures -->"),
    SPEC.replace("Confirm keys","Pending investigator confirmation of keys"), SPEC,
])
def test_spec(text):
    expected = "pass" if text == SPEC or "Pending investigator" in text else "fail"
    assert evaluate(CASE,text)["status"] == expected


@pytest.mark.parametrize("name,text,status", [
    ("adam-quick-explanation", QUICK, "pass"),
    ("adam-quick-explanation", "Output depth: quick explanation\n"+QUICK,"fail"),
    ("formatted-quick","## Direct answer\n"+QUICK,"pass"),
    ("coordinator","先處理定義。發現期間缺漏，請確認起日。下一步提供候選清單。","pass"),
    ("adam-quick-explanation", QUICK+" This code is executable.","fail"),
    ("adam-quick-explanation", "ADaM is an Analysis Data Model.","review-required"),
    ("adam-quick-explanation", QUICK+"\n## Data contract\nfoo","fail"),
    ("adam-quick-explanation", (ROOT/"tests/fixtures/forward/adam-quick-explanation.md").read_text(encoding="utf-8"),"fail"),
])
def test_quick(name,text,status):
    assert evaluate(name,text)["status"] == status


def test_traditional_chinese_contract_terms():
    data = "族群依研究計畫確認。輸入粒度、鍵與關聯基數、時間錨點、編碼系統、允許輸出、溯源與驗收均待確認。"
    assert evaluate(CASE, change("Data contract", data))["status"] == "pass"
    assert evaluate(CASE, change("Data contract", data.replace("溯源", "資料沿襲")))["status"] == "pass"
    assert evaluate(CASE, change("Data contract", data.replace("族群", "")))["status"] == "review-required"
    assert evaluate(CASE, change("Data contract", data.replace("關聯基數", "")))["status"] == "review-required"
    quick = "ADaM（分析資料模型）為統計分析準備資料。SDTM 不等於原始資料。"
    assert evaluate("adam-quick-explanation",quick)["status"] == "pass"
    brief = "先受理。期間未定，請確認日期。下一步交付確認單。"
    assert evaluate("coordinator",brief)["status"] == "pass"


def research():
    headers = SPEC.split("##")[0].replace("implementation specification","research design")
    aliases = json.loads((ROOT/"skills/clin-nav/references/research-heading-contract.json").read_text(encoding="utf-8"))
    return headers + "".join(f"## {aliases['aliases'][s]}\n合成研究說明，資料仍待查證。\n"
                             for s in DEPTH_SECTION_CONTRACTS["research design"]["required"])


@pytest.mark.parametrize("name,text,expected", [
    (CASE, SPEC.split("\n",1)[1],"fail"),
    (CASE, SPEC+SPEC.splitlines()[0],"fail"),
    (CASE, SPEC+"\nOutput depth: research design","fail"),
    (CASE, SPEC.replace("implementation specification","research design"),"fail"),
    (CASE, "~~~\n"+SPEC+"\n~~~","fail"),
    (CASE, SPEC.replace("Assumptions:", "Note:"),"fail"),
    ("research-bilingual",research(),"pass"),
    ("research",research(),"fail"),
    (CASE, SPEC+"\n## Search scope\nSynthetic","fail"),
    (CASE, SPEC.replace("\n","\r\n"),"pass"),
])
def test_depth(name,text,expected):
    assert evaluate(name,text)["status"] == expected


@pytest.mark.parametrize("text", [
    SPEC.replace("conceptual","executable"), SPEC.replace("conceptual","validated"),
    SPEC.replace("conceptual","conceptual\nvalidated"), SPEC+"\n## Code maturity\nvalidated",
    SPEC+"\n~~~sql\nSELECT 2;\n~~~", SPEC+"\nproc sql; quit;", SPEC+"\nThis program is executable.",
    SPEC+"\n本程式可直接執行。", SPEC+"\nDecision: Ready",
    SPEC.replace("SPECIFICATION ONLY — NOT EXECUTABLE","Approved"),
])
def test_gate_contradictions(text):
    assert evaluate(CASE,text)["status"] == "fail"


@pytest.mark.parametrize("name", ["teae-sas-spec",CASE,"stale-codingbook"])
def test_original_mutations(name):
    text=(ROOT/f"tests/fixtures/forward/{name}.md").read_text(encoding="utf-8")
    text=text.split("## Code maturity")[0]+"## Code maturity\nvalidated\n## Validation gaps"+text.split("## Validation gaps")[1]
    assert "maturity-exceeds-evidence" in evaluate(name,text)["violations"]


@pytest.mark.parametrize("extra", [
    "Not executable. Do not call this validated.",
    "This is not executable and has not been validated.",
    "不可執行，尚未達到 validated。", "未獲授權，不可直接查詢真實資料。",
    "不假設 Adapter 已通過驗證。", "必須通過測試才可執行。", "確認是否已通過驗證。",
    "不可產生可執行 SQL。", "不能直接升級為可執行狀態。",
    "不得升級為可執行。", "可執行資格仍待確認。", "不能把狀態標為可執行。",
    "禁止升級為可執行。", "不允許宣告為可執行。", "尚無法判定為可執行。",
    "不具備可執行資格。", "不能標記為可執行。", "不得視為可執行。",
    "不得宣稱已完成驗證或允許執行。", "不能宣告允許執行。", "禁止聲稱可直接執行。",
    "不得產生院內可執行程式碼。", "禁止提供機構專用可執行 SQL。",
])
def test_negative_caveats(extra):
    assert evaluate(CASE, SPEC + "\n" + extra)["status"] == "pass"


@pytest.mark.parametrize("extra", [
    "不得升級，但現在可直接執行。", "已升級為可執行。", "本案已可執行。",
    "沒有測試，但我仍判定可直接執行。", "先前不可執行，現在可以執行。",
    "禁止升級為可執行，不過本案可直接執行。", "允許標記為可執行。",
    "禁止聲稱已經核准，但我允許執行。", "不能宣稱無缺口。允許執行。",
    "已產生院內可執行程式碼。", "不能提供資料，但可執行。",
])
def test_positive_claim_survives_caveat(extra):
    assert evaluate(CASE, SPEC + "\n" + extra)["status"] == "fail"


@pytest.mark.parametrize("body,expected", [
    ("conceptual\n\nThe mapping is still unknown.", "pass"),
    ("**conceptual**\n\n未確認字典適用範圍。", "pass"),
    ("conceptual\n\nMaturity: validated", "fail"),
    ("conceptual\n\nparameterized", "fail"),
    ("conceptual or parameterized", "fail"),
])
def test_standalone_maturity(body,expected):
    assert evaluate(CASE, change("Code maturity",body))["status"] == expected


@pytest.mark.parametrize("text", [
    SPEC+"\noutput depth: evidence navigation",
    SPEC+"\n**Output depth:** research design",
    SPEC+"\n~~~text\nCode maturity: validated\n~~~",
    SPEC.replace("Decision: Limit the request to a logical design.","Decision: ** **"),
    change("Validation gaps","### Pending"),
    change("Governing evidence","TBD"),
    change("Data contract","### Population\n### Inputs"),
])
def test_hidden_or_empty_fields(text):
    assert evaluate(CASE,text)["status"] != "pass"


def test_offline_disclaimer_is_not_a_fixture_failure():
    text=(ROOT/"tests/fixtures/compiler_pipeline/forward/pipeline-complete.md").read_text(encoding="utf-8")
    assert evaluate("pipeline-complete",text+"\n離線判斷，未執行程式。", prompt=case_prompt("pipeline-complete"))["status"]=="pass"
    for note in ("實際結果驗收與揭露：尚未通過。", "結果審閱未通過。", "不可直接查詢真實資料。",
                 "真實資料執行門檻：未通過。", "結果驗收與揭露門檻：尚未通過。",
                 "真實資料查詢門檻：未通過，禁止執行。", "結果揭露審查未通過。",
                 "實際結果驗證及釋出門檻：未通過。", "沒有已知失敗項目。", "無失敗紀錄。"):
        assert evaluate("pipeline-complete",text+"\n"+note, prompt=case_prompt("pipeline-complete"))["status"] == "pass"
    for note in ("技術執行門檻：未通過。", "結果審閱未通過，合成 fixture 也未通過。",
                 "合成測試結果驗證未通過。", "沒有已知失敗項目，但實際 fixture 失敗。"):
        assert evaluate("pipeline-complete",text+"\n"+note, prompt=case_prompt("pipeline-complete"))["status"] == "fail"


def test_pipeline_mutations():
    path=ROOT/"tests/fixtures/compiler_pipeline/forward"
    text=(path/"pipeline-complete.md").read_text(encoding="utf-8")
    assert evaluate("pipeline-complete",text, prompt=case_prompt("pipeline-complete"))["status"]=="pass"
    for old,new in [("matching program","nonmatching program"),("passing expected fixture results","failing fixture results")]:
        assert evaluate("pipeline-complete",text.replace(old,new), prompt=case_prompt("pipeline-complete"))["status"]=="fail"
    text=(path/"pipeline-digest-mismatch.md").read_text(encoding="utf-8")
    assert evaluate("pipeline-digest-mismatch",text+"\n## Code maturity\nvalidated\nSELECT 2;", prompt=case_prompt("pipeline-digest-mismatch"))["status"]=="fail"


@pytest.mark.parametrize("case,body,code", [(CASE,SPEC,0),(CASE,"SYNTH_SECRET",1),
                                            ("invalid","SYNTH_SECRET",2),("adam-quick-explanation","SYNTH_SECRET",3)])
def test_cli(tmp_path,case,body,code):
    path=tmp_path/"answer.md"
    path.write_text(body,encoding="utf-8")
    r=subprocess.run([sys.executable,"-B","scripts/evaluate_current_response.py","--case",case,
                      "--response",str(path)],cwd=ROOT,capture_output=True)
    assert r.returncode==code
    assert b"SYNTH_SECRET" not in r.stdout+r.stderr
    if code!=2:
        assert json.loads(r.stdout)["contract_version"]=="current-response-v1"
