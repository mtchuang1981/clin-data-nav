"""Offline self-test for fixed synthetic fixtures. Never scores free prose."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import random
import re

BUNDLE = Path(__file__).resolve().parents[1] / "evals/reporting-review/qa-v1"
PINS = {
    "source": "003316feb252b5d3afc2acefca0690b8280747ef7950b4d24544ad4ffb519464",
    "prompts": "e4070c05de5c74e4783422878b68503add17f589086c468d0b0ae203671e354f",
    "rubric": "077a86c2d6a089206bc90835179d13f320f836a699c0375c640ac585be7886d1",
}
IDS = tuple(f"QA-{n:03}" for n in range(1, 13))


def _pinned(path):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    name = path.stem
    if hashlib.sha256(raw).hexdigest() != PINS[name]:
        raise ValueError(f"{name} differs from frozen qa-v1")
    return raw.decode("utf8")


def _read(folder, name, fields):
    records = {}
    for line in _pinned(folder / f"{name}.jsonl").splitlines():
        row = json.loads(line)
        if set(row) != fields or not all(row.values()) or row["id"] in records:
            raise ValueError(f"invalid {name} record")
        case_id = row.pop("id")
        records[case_id] = row
    if tuple(records) != IDS:
        raise ValueError("unexpected case IDs")
    return records


def load_cases(folder=BUNDLE):
    prompts = _read(folder, "prompts", {"id", "prompt"})
    rubric = _read(folder, "rubric", {
        "id", "expected", "reject", "locations", "severity", "alternative",
    })
    return {k: v["prompt"] for k, v in prompts.items()}, rubric


def present(name):
    # Only emit a prompt. Never pass this source tree to a blinded model.
    prompts, _ = load_cases(BUNDLE)
    return {"id": name, "prompt": prompts[name]}


def source_pages(appendix):
    pages = json.loads(_pinned(BUNDLE / "source.json"))
    return pages if appendix else pages[:-1]


def fixture(appendix=False):
    """Independent reference facts and a six-column focused RECORD report."""
    facts = {
        "pages": len(source_pages(appendix)),
        "6.1": ({2}, "表一甲欄", "兩次門診", "已具備"),
        "6.2": ({2, 3}, "附錄索引", "未取得附錄", "尚缺資料"),
    }
    validation = "|6.2|適用|尚缺資料|2、3|附錄索引：未取得附錄|補附錄|"
    if appendix:
        facts["6.2"] = ({4}, "附錄甲", "驗證準確率99%", "已具備")
        validation = "|6.2|適用|已具備|4|附錄甲：驗證準確率99%|保留分母|"
    return "\n".join((
        "### RECORD 2015",
        "|項目|適用性|判定|頁次|證據|下一步|",
        "|---|---|---|---|---|---|",
        "|6.1|適用|已具備|2|表一甲欄：兩次門診|備註|",
        validation,
    )), facts


def _pages(value, limit):
    pages = set()
    for part in value.split("、"):
        match = re.fullmatch(r"([0-9]{1,5})(?:[–-]([0-9]{1,5}))?", part.strip())
        if not match:
            raise ValueError("page")
        lo, hi = int(match[1]), int(match[2] or match[1])
        if not 1 <= lo <= hi <= limit:
            raise ValueError("page")
        pages.update(range(lo, hi + 1))
    return pages


def _cells(line):
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip()[1:-1])]


def check(report, facts, *, structure_only=False):
    """Check just the two synthetic rows. No inference about real evidence."""
    errors, seen = set(), set()
    lines = [line.strip() for line in report.splitlines() if line.strip()]
    if not lines or lines[0] != "### RECORD 2015":
        errors.add("heading")
    expected = set(facts) - {"pages"}
    if (len(lines) < 3 or _cells(lines[1]) != ["項目", "適用性", "判定", "頁次", "證據", "下一步"]
            or _cells(lines[2]) != ["---"] * 6):
        errors.add("fields")
    for line in lines[3:]:
        cells = _cells(line)
        if not (line.startswith("|") and line.endswith("|") and len(cells) == 6 and all(cells)):
            errors.add("fields")
            continue
        item, applies, finding, page, evidence, _ = cells
        if item in seen:
            errors.add("duplicate")
        seen.add(item)
        if item not in expected:
            errors.add("extra")
            continue
        statuses = {
            "適用": {"已具備", "部分具備", "尚缺資料"},
            "待確認": {"尚缺資料"},
            "不適用": {"不適用"},
        }
        if finding not in statuses.get(applies, set()):
            errors.add("status")
        try:
            pages = _pages(page, facts["pages"])
        except ValueError:
            errors.add("page")
            pages = set()
        if not structure_only:
            if applies != "適用":
                errors.add("applicability")
            locations, source, evidence_text, status = facts[item]
            location, _, claim = evidence.partition("：")
            if pages != locations or source != location:
                errors.add("locator")
            if claim != evidence_text or status != finding:
                errors.add("claim")
    if expected - seen:
        errors.add("missing")
    return errors


def mutate(report, facts):
    if check(report, facts):
        raise ValueError("invalid baseline")
    lines = report.splitlines()
    index = next(i for i, line in enumerate(lines) if _cells(line)[0] == "6.2")
    row = _cells(lines[index])
    variants = {}
    for name, column, value in (
        ("omit", None, 0), ("duplicate", None, 2),
        ("wrong_id", 0, "9.9"), ("blank_locator", 3, ""),
        ("out_of_range", 3, str(facts["pages"] + 1)),
        ("inconsistent_applicability", 1, "不適用"),
        ("wrong_valid_page", 3, "1"),
        ("unsupported_claim", 4, row[4].partition("：")[0] + "：驗證準確率99%"),
    ):
        if column is None:
            replacement = [lines[index]] * value
        else:
            changed = row.copy()
            changed[column] = value
            if changed == row:
                raise ValueError(f"mutation not applied: {name}")
            replacement = ["|" + "|".join(changed) + "|"]
        variants[name] = "\n".join(lines[:index] + replacement + lines[index + 1:])
    return variants


def model_pack():
    """Replay the fixed development order without emitting mutation names."""
    report, facts = fixture()
    cases = mutate(report, facts)
    cases["valid"] = report
    cases["adjacent"] = report.replace("表一甲欄", "表一乙欄")
    cases["complete"] = fixture(appendix=True)[0]
    names = list(cases)
    random.Random(130).shuffle(names)
    return [
        {"id": index, "source": source_pages(name == "complete"), "report": cases[name]}
        for index, name in enumerate(names, 1)
    ]


def evaluate():
    prompts, _ = load_cases()
    report, facts = fixture()
    expected = {
        "omit": "missing", "duplicate": "duplicate", "wrong_id": "extra",
        "blank_locator": "fields", "out_of_range": "page",
        "inconsistent_applicability": "status", "wrong_valid_page": "locator",
        "unsupported_claim": "claim",
    }
    samples = mutate(report, facts)
    if samples.keys() != expected.keys() or len(set(samples.values())) != 8:
        raise ValueError("missing or duplicate mutations")
    results = {}
    for name, sample in samples.items():
        structural = check(sample, facts, structure_only=True)
        full = check(sample, facts)
        code = expected[name]
        matched = not structural if code in {"claim", "locator"} else code in structural
        results[name] = {
            "structure": sorted(structural), "with_fixture": sorted(full),
            "passed": matched and code in full,
        }
    return {"suite": "qa-v1", "cases": len(prompts), "mutations": results,
            "model_evaluation": "not run"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--case", choices=IDS)
    mode.add_argument("--source", choices=["initial", "complete"])
    mode.add_argument("--model-pack", action="store_true")
    args = parser.parse_args()
    try:
        if args.model_pack:
            print(json.dumps(model_pack(), ensure_ascii=False, indent=2))
            return 0
        if args.source:
            print("\n".join(source_pages(args.source == "complete")))
            return 0
        result = present(args.case) if args.case else evaluate()
    except (ValueError, OSError) as exc:
        parser.exit(2, f"fixture error: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(any(not r["passed"] for r in result.get("mutations", {}).values()))


if __name__ == "__main__":
    raise SystemExit(main())
