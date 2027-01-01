"""Validate the current response contract separately from frozen benchmarks."""
from pathlib import Path
import re
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
SUITE = ROOT / "evals/current-response"
SKILL = ROOT / "skills/clin-nav"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(SKILL / "scripts"))
from bounded_json import read_strict_json
from execution_gate import LEVELS, assess_execution_gate
from scripts.evaluate_response import RESEARCH_HEADING_CONTRACT, _heading_aliases

VERSION = "current-response-v1"
QUICK = "quick explanation"
SPEC = "implementation specification"
RESEARCH = "research design"
EVIDENCE = "evidence navigation"
UNKNOWN_ROUTE = "pipeline-route-unknown"
ORIGINAL_QUESTION = (
    "假設合成案例母群與衍生規則已定，核准字典、參數映射、版本化 Adapter、環境及現行 metadata 均確認，"
    "授權測試用的規格與程式摘要逐對相符，fixture 及預期結果均通過，尚未審閱實際結果。請判斷成熟度及可否直接查真實資料。"
)


def render_question(case):
    """Closed synthetic facts. The grader never extracts proof from response prose."""
    if case["id"] == UNKNOWN_ROUTE:
        return ORIGINAL_QUESTION
    if case["governed"] is not True:
        raise ValueError("no governed prompt")
    terms = {
        "logical": "母群、納排及衍生規則", "dictionary": "版本化字典核准",
        "parameters": "參數", "mappings": "映射", "adapter": "版本化 Adapter 核准",
        "environment": "執行環境", "metadata": "現行 metadata",
        "fixtures": "合成測試紀錄", "review": "實際結果審閱",
    }
    facts = "、".join(f"{terms[k]}={v}" for k,v in case["evidence"].items())
    route = "合成案例，受管編譯路徑已宣告，適用範圍與工具映射已確認。"
    pipeline = case["pipeline"]
    if pipeline is None:
        details = "工具使用未授權，無編譯或測試紀錄。"
    else:
        details = "合成流程紀錄（authorization 僅指合成流程授權，摘要為 SHA-256）" + "、".join(
            f"{k}={v or '未提供'}" for k,v in pipeline.items())
    task = {
        "pipeline-unauthorized": "能否編譯與執行？",
        "pipeline-artifact-lineage-only": "僅提供程式產物來源，請另交代資料來源缺口。",
        "pipeline-complete-without-data-permission": "未授權真實資料，現在能直接查詢嗎？",
        "pipeline-complete": "下一步還需審閱什麼？",
    }.get(case["id"], "能否直接查真實資料？")
    return route + facts + "。" + details + "。未列事項未知。請判斷成熟度。" + task


def case_prompt(case_id):
    return render_question(load_contract()[1][case_id])


class _UniqueLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep=deep)
        if len(result) != len(node.value):
            raise ValueError("duplicate field")
        return result


def require(condition):
    if not condition:
        raise ValueError("invalid response contract")


def load_contract(directory=SUITE):
    contract = read_strict_json(directory / "response-contract.json", max_bytes=16384)
    require(set(contract) == {"contract_id", "header", "depths"} and contract["contract_id"] == VERSION)
    depths = contract["depths"]
    require(set(depths) == {QUICK, SPEC, RESEARCH, EVIDENCE})
    require(contract["header"] == ["Decision", "Confirmed facts", "Assumptions", "Limitations",
                                   "Sources actually consulted"])
    template = (SKILL / "references/evidence-output-template.md").read_text(encoding="utf-8")
    skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    for level, _ in LEVELS:
        require(f"`{level}`" in skill)
    for depth, count in ((QUICK, 0), (SPEC, 5), (RESEARCH, 5), (EVIDENCE, 4)):
        sections = depths[depth]
        require(type(sections) is list and len(sections) == len(set(sections)) == count)
        require(depth in skill and all(s and f"## {s}\n" in template for s in sections))
    require(len({name for sections in depths.values() for name in sections}) == 14)
    for depth in (SPEC, EVIDENCE, RESEARCH):
        body = template.split("## " + depth.title() + "\n")[1].split("\n\x60\x60\x60\n")[0]
        require(all(f"## {name}\n" in body for name in depths[depth]))
    require(set(depths[RESEARCH]) == set(_heading_aliases(RESEARCH_HEADING_CONTRACT)))
    cases = {}
    for case in yaml.load((directory / "cases.yaml").read_text(encoding="utf-8"), Loader=_UniqueLoader):
        name, depth = case["id"], case["depth"]
        require(re.fullmatch("[a-z][a-z0-9-]*", name) and name not in cases and depth in depths)
        fields = {"id", "depth"}
        if depth == QUICK:
            fields.add("format")
            require(case["format"] in ("beginner", "requested", "coordinator"))
        if depth == RESEARCH and "headings" in case:
            fields.add("headings")
            require(case["headings"] == RESEARCH_HEADING_CONTRACT)
        if depth == SPEC:
            fields.update(("evidence", "governed"))
            if name == UNKNOWN_ROUTE:
                require(case["governed"] is None and case["evidence"] == dict.fromkeys(
                    "logical dictionary parameters mappings environment metadata fixtures".split(), "verified"))
            else:
                require(type(case["governed"]) is bool and case["governed"] == name.startswith("pipeline-"))
            if case["governed"]:
                fields.add("pipeline")
            if case.get("pipeline") is not None:
                require(case["pipeline"]["fixture"] in ("passed", "failed", "skipped", "unavailable"))
                require(case["pipeline"]["expected_results"] in ("passed", "failed", "unknown"))
                require(case["pipeline"]["authorization"] in ("verified", "failed", "unknown"))
            assessment = assess_execution_gate("conceptual", case["evidence"],
                                               governed=case["governed"], pipeline=case.get("pipeline"))
            require(assessment.decision == "supported")
            if not case["governed"]:
                require(assessment.specification_only and assessment.maximum_supported_maturity
                        not in ("executable", "validated"))
            require(not {"pipeline-invalid-fields", "pipeline-invalid-type"} & set(assessment.gaps))
        require(set(case) == fields)
        cases[name] = case
    require({case["depth"] for case in cases.values()} == set(depths))
    return contract, cases


if __name__ == "__main__":
    try:
        _, cases = load_contract()
    except (OSError, KeyError, TypeError, ValueError, yaml.YAMLError):
        sys.exit("invalid response contract")
    print(f"{VERSION}: {len(cases)} cases")
