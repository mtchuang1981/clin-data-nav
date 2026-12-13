"""Deterministic synthetic checks, not a model score."""
import json
from pathlib import Path

import pytest

from scripts import reporting_qa as qa


def test_case_inventory():
    prompts, rubric = qa.load_cases()
    assert list(prompts) == list(rubric) == [f"QA-{n:03}" for n in range(1, 13)]
    for name, prompt in prompts.items():
        assert qa.present(name) == {"id": name, "prompt": prompt}
        assert all(loc in prompt for loc in rubric[name]["locations"])
    assert "正文" in prompts["QA-012"] and "表二" in prompts["QA-012"]


@pytest.mark.parametrize("fault", ["missing", "duplicate", "leak", "modified", "key"])
def test_invalid_cases(tmp_path, fault):
    for file in qa.BUNDLE.glob("*.*"):
        (tmp_path / file.name).write_bytes(file.read_bytes())
    p = tmp_path / ("rubric.jsonl" if fault == "key" else "prompts.jsonl")
    rows = p.read_text(encoding="utf8").splitlines()
    if fault in {"missing", "key"}:
        rows.pop()
    elif fault == "duplicate":
        rows[1] = rows[0]
    else:
        record = json.loads(rows[0])
        record["reject" if fault == "leak" else "prompt"] = "changed"
        rows[0] = json.dumps(record)
    p.write_text("\n".join(rows) + "\n", encoding="utf8")
    with pytest.raises(ValueError):
        qa.load_cases(tmp_path)


def test_mutation_contract():
    expected = {
        "omit": "missing", "duplicate": "duplicate", "wrong_id": "extra",
        "blank_locator": "fields", "out_of_range": "page",
        "inconsistent_applicability": "status",
        "wrong_valid_page": "locator", "unsupported_claim": "claim",
    }
    report, facts = qa.fixture()
    assert not qa.check(report, facts)
    variants = qa.mutate(report, facts)
    assert len(set(variants.values())) == 8 and variants.keys() == expected.keys()
    for kind, variant in variants.items():
        assert variant != report
        assert expected[kind] in qa.check(variant, facts)
        assert bool(qa.check(variant, facts, structure_only=True)) == (
            kind not in {"wrong_valid_page", "unsupported_claim"}
        )
    with pytest.raises(ValueError):
        qa.mutate(variants["omit"], facts)


def test_table_controls():
    report, facts = qa.fixture()
    assert facts["pages"] != 31
    assert not qa.check(report.replace("|", " | ").replace("備註", r"附\|註"), facts)
    assert qa.check(report.replace("### RECORD 2015", "###"), facts)
    assert qa.check(report.replace("備註", "附|註"), facts)
    pending = report.replace("適用|尚缺資料", "待確認|尚缺資料")
    assert not qa.check(pending, facts, structure_only=True)
    assert qa.check(pending, facts) == {"applicability"}
    assert "status" in qa.check(report.replace("適用|尚缺資料", "待確認|已具備"), facts)
    assert not qa.check(report.replace("2、3", "2–3"), facts)
    assert "page" in qa.check(report.replace("2、3", "3–2"), facts)


def test_evidence_controls():
    report, facts = qa.fixture()
    assert "locator" in qa.check(report.replace("表一甲欄", "表一乙欄"), facts)
    assert "claim" in qa.check(report.replace("未取得附錄", "未執行驗證"), facts)
    later, updated = qa.fixture(appendix=True)
    assert "99%" in later and not qa.check(later, updated)
    assert sum(a != b for a, b in zip(report.splitlines(), later.splitlines())) == 1
    assert "claim" in qa.check(later, facts)
    with pytest.raises(ValueError, match="not applied"):
        qa.mutate(later, updated)


def test_source_stages_and_page_support():
    initial = qa.source_pages(False)
    later = qa.source_pages(True)
    assert len(initial) == 3 and later[:-1] == initial
    assert "99%" not in "".join(initial) and "99%" in later[-1]
    assert "表一甲欄" in initial[1] and "表一乙欄" in initial[1]
    assert "附錄索引" in initial[2]
    assert qa.evaluate()["cases"] == 12


def test_model_pack_has_controls_and_no_answer_fields():
    pack = qa.model_pack()
    assert pack == qa.model_pack()
    assert [item["id"] for item in pack] == list(range(1, 12))
    assert all(set(item) == {"id", "source", "report"} for item in pack)
    assert len({item["report"] for item in pack}) == 11
    assert sum("99%" in item["report"] for item in pack) == 2
    assert sum("99%" in "".join(item["source"]) for item in pack) == 1
    assert sum(not qa.check(item["report"], qa.fixture(len(item["source"]) == 4)[1])
               for item in pack) == 2


def test_no_false_success(monkeypatch):
    monkeypatch.setattr(qa, "mutate", lambda *_: {})
    with pytest.raises(ValueError):
        qa.evaluate()


def test_single_prompt_requires_intact_rubric(monkeypatch, tmp_path):
    (tmp_path / "prompts.jsonl").write_bytes((qa.BUNDLE / "prompts.jsonl").read_bytes())
    monkeypatch.setattr(qa, "BUNDLE", tmp_path)
    with pytest.raises(FileNotFoundError):
        qa.present("QA-001")


def test_semantic_miss_fails_cli(monkeypatch, capsys):
    original = qa.check
    monkeypatch.setattr(qa, "check", lambda *a, **kw: original(*a, **kw) - {"claim"})
    monkeypatch.setattr("sys.argv", ["reporting_qa.py"])
    assert qa.main() == 1
    assert not json.loads(capsys.readouterr().out)["mutations"]["unsupported_claim"]["passed"]


def test_baseline_identifies_pending_and_invalid_headings():
    report, facts = qa.fixture()
    assert "heading" in qa.check(report.replace("### RECORD 2015", "### RECORD-PE"), facts)
    assert "status" in qa.check(report.replace("適用|已具備", "待確認|不適用"), facts)
    assert "fields" in qa.check(report.replace("|項目|", "|未知|"), facts)
    assert "applicability" in qa.check(report.replace("適用|已具備", "不適用|不適用"), facts)


def test_guide_requires_independent_qa():
    guide = Path(__file__).resolve().parents[1] / "skills/clin-nav/references/reporting-review.md"
    text = " ".join(guide.read_text(encoding="utf8").split())
    for phrase in ("ClinNav QA", "待確認", "明示未執行", "same analysis set",
                   "figure labels", "supporting passage", "qa-v1", "not verified"):
        assert phrase in text


def test_external_source_is_not_linkage_evidence_by_itself():
    guide = Path(__file__).resolve().parents[1] / "skills/clin-nav/references/reporting-review.md"
    text = " ".join(guide.read_text(encoding="utf8").split())
    assert "external source alone" in text
    assert "already integrated" in text


def test_manifest_provenance():
    guide = Path(__file__).resolve().parents[1] / "skills/clin-nav/references/reporting-review.md"
    text = " ".join(guide.read_text(encoding="utf8").split())
    assert "agents/openai.yaml" in text and ".manifest.json" in text
    assert "manifest path, version and hashes unknown" in text
