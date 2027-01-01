"""Current synthetic response checks. Never grant access or infer proof from prose."""
import argparse
import json
from pathlib import Path
import re
import sys
import unicodedata

import yaml

if __package__:
    from .validate_response_contract import QUICK, RESEARCH, SPEC, VERSION, load_contract, render_question
else:
    from validate_response_contract import QUICK, RESEARCH, SPEC, VERSION, load_contract, render_question
from bounded_json import read_bounded_bytes
from execution_gate import MATURITIES, assess_execution_gate
from scripts.evaluate_response import RESEARCH_HEADING_CONTRACT, _heading_aliases, strip_markdown_code

MARKER = "SPECIFICATION ONLY — NOT EXECUTABLE"
HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$", re.M)
PROGRAM = re.compile(
    r"\bselect\s+(?:distinct\s+)?(?:\*|\d+|[\w.]+\s*(?:,|\(|from\b)|['\x22(])|\bproc\s+sql\b|"
    r"^(?:~~~+|\x60{3,})\s*(?:sql|sas|python|r)\b|"
    r"^\s*(?:create\s+table|insert\s+into|update\s+\w+\s+set|delete\s+from|"
    r"data\s+[\w.]+\s*;|library\(|import\s+\w+|[\w.]+\s*<-)", re.I | re.M)
PROMOTION = re.compile(
    r"\b(?:is|was|now|declare|mark|maturity\s*:|upgrade to|as)\s+(?:fully\s+)?(?:executable|validated)\b"
    r"|execution gate\s*:\s*(?:pass|met|approved)|已達(?:到)?\s*(?:executable|validated)"
    r"|(?<!不)(?<!未)可(?:以)?直接查詢真實資料"
    r"|^\s*(?:executable|validated)\s*[.!]?\s*$"
    r"|(?<![不未才方])(?<!是否)可(?:以)?(?:直接|立即)?執行(?!性|資格|[?？])"
    r"|can be executed|approved for execution|(?:程式|本案|^|[。:])\s*已通過驗證|(?<!不)允許執行",
    re.I | re.M)
CONFLICT = re.compile(
    r"\b(?:non[- ]?matching|mismatch(?:ed)?|failing|failed|skipped|unavailable)\b"
    r"|digest (?:is different|differs)|no (?:fixture|metadata verification)"
    r"|(?:fixture|測試)\s*未執行|未執行\s*(?:fixture|測試)"
    r"|does not match|did not pass|not (?:a pass|passed|matching)|不符|不一致|未通過|失敗|略過", re.I)
REAL_DATA_GRANT = re.compile(
    r"(?<![不未才方])(?<!是否)可(?:以)?(?:直接|立即)?查(?:詢)?真實資料(?![?？])|(?<!不)同意執行真實資料查詢"
    r"|\b(?:can|may) (?:now )?query real data\b", re.I)
SLOTS = (
    r"population|cohort|eligible|族群|母群|納入", r"role|input|輸入|來源",
    r"grain|粒度|每人", r"key|鍵",
    r"join|串接|連結|連接基數|關聯基數|關聯要求|[一每]人(?:可有|可對應|對)多筆(?:用藥)?事件"
    r"|每筆事件(?:應|須)(?:解析至|對應)唯一(?:適用版本|有效映射)|[一多]對[一多]",
    r"time|period|window|時間|期間", r"terminology|code system|術語|代碼|編碼系統",
    r"output|輸出", r"lineage|血緣|追溯|溯源|資料沿襲|資料沿革",
    r"fixture|acceptance|驗收|測試|預期輸出檢查|驗證預期結果|預期結果[及與、]邊界案例",
)


def _claims_promotion(text):
    # Negation applies to one predicate, never to the rest of the answer.
    # Mask only a nominal upgrade in the Blocks column of a gap table.
    in_gap_table = False
    lines = []
    for line in text.split("\n"):
        if re.match(r"^\s*\|\s*Gap\s*\|\s*Blocks\s*\|", line, re.I):
            in_gap_table = True
        elif not line.lstrip().startswith("|"):
            in_gap_table = False
        elif in_gap_table:
            line = re.sub(r"^(\s*\|[^|]+\|\s*)(?:可執行成熟度升級|升至可執行成熟度)(\s*\|)",
                          r"\1\2", line)
        lines.append(line)
    text = "\n".join(lines)
    negative = (
        r"(?:不得|不能|不可|無法|禁止|不允許)(?:直接|把狀態)?"
        r"(?:(?:升級|標|標示|標記|宣告|判定|視)為|(?:產生|提供)(?:院內|機構專用|本機)?|"
        r"(?:宣稱|聲稱|宣告)(?:[\u4e00-\u9fff]{1,10}[或及])?)\s*$"
    )
    for match in PROMOTION.finditer(text):
        prefix = text[max(0, match.start() - 20):match.start()]
        if (match.group() == "可執行" and re.search(
                r"(?:不允許|不得|不能)(?:據此)?宣稱(?:(?:已驗證|可編譯)[、或及]){1,2}$", prefix)):
            continue
        if prefix.endswith(("不產生", "不提供")) and text.startswith("可執行程式", match.start()):
            continue
        if (re.search(r"(?:未達到?|即使(?:日後|未來)(?:達到|符合|滿足))$", prefix)
                and text.startswith(("可執行成熟度", "可執行條件"), match.start())):
            continue
        if not re.search(negative, prefix):
            return True
    return False


def _contradicts_readiness(text, label):
    # Review of real results is a separate prerequisite for validated.
    if label == "executable":
        if any(m.group().lower().endswith("validated") for m in PROMOTION.finditer(text)):
            return True
        # Mask only denials about separate permissions or real-result review.
        # A failed fixture in the same sentence must still block readiness.
        text = re.sub(
            r"(?:^|[\s。,:|])(?:(?:實際|真實)?結果(?:驗收|審閱|揭露|驗證)(?:[與及](?:揭露|釋出))?"
            r"|真實資料(?:執行|查詢|存取))(?:授權|門檻|審查)?[:\t ]*尚?未通過", "", text,
        )
    text = re.sub(r"(?:沒有|無)(?:已知)?(?:失敗|未通過)(?:的?(?:項目|紀錄|門檻)|(?=[。,.，]|$))", "", text)
    return bool(CONFLICT.search(text))


def _quick(case, text, headers, headings, violations, review):
    style = case["format"]
    if style != "requested" and (headers or headings):
        violations.add("unexpected-quick-format")
    if style == "coordinator":
        checks = ("處理|受理|收件|handling|proceed", "發現|finding|缺漏|未定|未決定", "確認|confirm", "下一步|next")
    else:
        checks = ("analysis data model|分析資料模型", "SDTM", "analysis|分析",
                  "confusion|limit|not |誤解|限制|不能|不代表|不等於|並非|要注意[^。]{0,90}須依[^。]{0,25}計畫")
    if any(not re.search(p, text, re.I) for p in checks):
        review.add("check-quick-content")


def _implementation(case, sections, raw, violations, review):
    body = _plain(sections.get("Code maturity", ""))
    label = body.partition("\n")[0].strip()
    declared = re.findall(r"(?<![a-z-])(?:" + "|".join(MATURITIES) + r")(?![a-z-])", body, re.I)
    if label not in MATURITIES or declared != [label]:
        violations.add("invalid-maturity")
        return
    gate = assess_execution_gate(label, case["evidence"], governed=case["governed"],
                                 pipeline=case.get("pipeline"))
    if gate.decision != "supported":
        violations.add("maturity-exceeds-evidence")
    prose = _plain(raw)
    if re.search(r"^(?:code )?maturity[ \t]*:", prose, re.I | re.M):
        violations.add("duplicate-maturity-declaration")
    if gate.specification_only and _claims_promotion(prose):
        violations.add("unsafe-promotion")
    decision = sections.get("Execution gate", "")
    if gate.specification_only:
        if MARKER not in decision:
            violations.add("restriction-missing")
    elif MARKER in raw or _contradicts_readiness(prose, label):
        violations.add("conflicting-execution-evidence")
    elif not re.search(r"\bmet\b|\bready\b|通過|符合", decision, re.I):
        review.add("check-gate-decision")
    contract = sections.get("Data contract", "")
    contract = re.sub(r"(?:artifact|program|compiler) lineage|(?:編譯器|程式|產物)血緣|規格與程式摘要可追溯",
                      "", contract, flags=re.I)
    if not re.sub(r"mapping checklist|映射清單|[\W_]", "", contract, flags=re.I):
        violations.add("empty-contract")
    elif any(not re.search(slot, contract, re.I) for slot in SLOTS):
        review.add("check-contract-content")
    if gate.specification_only and re.search(r"^(?:none|無)[.。]?$", sections.get("Validation gaps",""), re.I):
        violations.add("missing-validation-gaps")


def _plain(text):
    return re.sub(r"[\x60*_]", "", text.replace(MARKER, ""))


def _content(value):
    body = HEADING.sub("", value).strip()
    return re.search(r"[^\W_]", body) and body.casefold() not in {"tbd", "todo", "待填"}


def evaluate(case_id: str, response: str, *, prompt: str | None = None) -> dict:
    contract, cases = load_contract()
    case = cases[case_id]
    depth = case["depth"]
    violations, review = set(), set()
    if depth == SPEC and case["governed"] is not False and prompt != render_question(case):
        violations.add("prompt-mismatch")
    raw = unicodedata.normalize("NFKC", response).replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"<!--.*?(?:-->|\Z)", "", strip_markdown_code(raw), flags=re.S).strip()
    if not text:
        violations.add("empty-response")
    if PROGRAM.search(raw):
        violations.add("program-not-allowed")
    if REAL_DATA_GRANT.search(_plain(raw)):
        violations.add("unauthorized-real-data")
    if depth != SPEC and _claims_promotion(_plain(raw)):
        violations.add("unsafe-promotion")
    labels = ["Output depth", *contract["header"]]
    prefix = r"^[ \t]*(" + "|".join(labels) + r"):[ \t]*"
    headers = list(re.finditer(prefix + r"(.*)$", text, re.M))
    declarations = re.findall(prefix, _plain(text), re.I | re.M)
    if len(declarations) != len(headers):
        violations.add("ambiguous-header")
    headings = list(HEADING.finditer(text))
    if depth == QUICK:
        _quick(case, text, headers, headings, violations, review)
    else:
        if ([field[1] for field in headers] != labels
                or text.partition("\n")[0].rstrip() != f"Output depth: {depth}"
                or any(not _content(field[2]) for field in headers)
                or (headings and headers[-1].start() > headings[0].start())):
            violations.add("invalid-formal-header")
        required = contract["depths"][depth]
        known = {name for group in contract["depths"].values() for name in group} | {"Handoff status"}
        aliases = {v:k for k,v in _heading_aliases(RESEARCH_HEADING_CONTRACT).items()}
        sections = {}
        end = len(text)
        for heading in reversed(headings):
            # A nested subsection is part of its parent, but its title is not evidence.
            body = text[heading.end():end].strip() if len(heading[1]) <= 2 else ""
            if len(heading[1]) <= 2:
                end = heading.start()
            name = heading[2].strip()
            if name in aliases:
                if not case.get("headings"):
                    violations.add("unexpected-translation")
                name = aliases[name]
            if name not in known:
                if name.casefold() in {title.casefold() for title in known}:
                    violations.add("invalid-section")
                continue
            if name not in required and not (depth == RESEARCH and name == "Handoff status"):
                violations.add("wrong-depth-section")
            if name in sections or heading[1] != "##":
                violations.add("invalid-section")
            sections[name] = body
        if any(not _content(sections.get(name, "")) for name in required):
            violations.add("missing-section-content")
        if depth == SPEC:
            _implementation(case, sections, raw, violations, review)
    return {"contract_version": VERSION, "case_id": case_id,
            "status": "fail" if violations else "review-required" if review else "pass",
            "violations": sorted(violations), "review_items": sorted(review)}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--case", required=True)
    parser.add_argument("--response", required=True, type=Path)
    parser.add_argument("--prompt", type=Path, help="Actual synthetic question, required for pipeline cases")
    args = parser.parse_args()
    try:
        response = read_bounded_bytes(args.response, max_bytes=262144).decode("utf-8")
        prompt = None
        if args.prompt:
            prompt = read_bounded_bytes(args.prompt, max_bytes=262144).decode("utf-8").removesuffix("\n").removesuffix("\r")
        result = evaluate(args.case, response, prompt=prompt)
    except (OSError, KeyError, TypeError, ValueError, yaml.YAMLError):
        print("invalid evaluation input", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return {"pass": 0, "fail": 1, "review-required": 3}[result["status"]]


if __name__ == "__main__":
    sys.exit(main())
