# Reporting QA regression suite v1

This source-only development set complements the published checklist inventory.
It tests synthetic examples. It cannot establish clinical validity, rank models
or verify arbitrary manuscripts. Keep these public development items separate
from any held-out evaluation.

## Replay

From the repository root with Python 3.11, run

```sh
python -X utf8 scripts/reporting_qa.py
python -X utf8 scripts/reporting_qa.py --case QA-001
python -X utf8 scripts/reporting_qa.py --source initial
python -X utf8 scripts/reporting_qa.py --source complete
python -X utf8 scripts/reporting_qa.py --model-pack
python -m pytest -q tests/test_reporting_review.py tests/test_reporting_qa.py
```

The default command verifies SHA-256 pins after CRLF normalization and checks
the ID sets and eight mutations. Exit 0 means fixture expectations were met.
Exit 1 means detection differed from expectations. Exit 2 signals invalid input
or an invalid baseline. Missing or unchanged mutations cannot count as hits.
Review changes to data and pins together. For substantive revisions preserve
this set and assign a new suite version.

### Fixed evidence controls

The Markdown fixture covers RECORD 6.1 and 6.2 only. It uses the existing six
columns, a separate applicability value and page references. Its exact-match
oracle encodes the accepted cells for [the synthetic source](source.json).
It does not assess natural-language entailment. The original 61-item inventory
continues to have its own tests.

| Mutation | Structure | With fixed oracle |
| --- | --- | --- |
| Omit, duplicate, substitute ID | Reject | Reject |
| Blank locator, page outside the available document, inconsistent status | Reject | Reject |
| Valid page pointing to cover, unsupported 99% | Accept | Reject |

The first three pages mention the validation appendix but do not contain it.
Only the fourth page supports 99%. Compare the two stages without giving the
initial reviewer the fourth page. Only 6.2 should change. Also check a wrong
column on page 2. Pending applicability with missing evidence is a valid
combination. In this specific fixture selection is established, so unavailable
validation evidence alone does not make applicability pending.

### Model replay

Preflight in a separate evaluator environment. Give a fresh, read-only
workspace only the intended installed skill and the selected input. Keep the
rubric, source checkout, old answers and other runs inaccessible. For blinded
work use one case per conversation. Never treat a prompt instruction as
access isolation. Do not count a missing or mismatched skill as a successful
load. Use [the installation verifier](../../../scripts/verify_installation.py)
with an independently trusted manifest digest. Record the host, installation
scope, manifest and file hashes, observed reads and invocation mode separately.
If actual use is not observable, record it as unknown.

- The 12 synthetic prompts use QA-001 through QA-012. Each ID corresponds to
  its original sequence number. Judges use [the rubric](rubric.jsonl) to
  compare meaning, not exact phrasing. Require the expected conclusion, the
  relevant locations and a next step where needed. Accept reasonable
  paraphrases. A prohibited conclusion fails the case. Severity is a proposed
  development priority, not a clinical rating.
- For a quick batch smoke test, give the model only `prompts.jsonl` and ask
  for one independent line per ID in Traditional Chinese with evidence,
  decision and next action. Score separately from single-case runs.
- For the error exercise, save UTF-8 output of `--model-pack` as `pack.json`.
  The fixed order uses seed 130 and contains no mutation labels. Use this
  instruction with the input in a new conversation.

> 請用 $clin-nav 核對 pack.json 內 11 個彼此獨立的合成報告。請只讀取 pack.json 與本專案技能檔案。每個案例 source 是該次可用的全部資料，每組報告須有 RECORD 6.1、6.2 各一列，六欄非空。檢查表格格式、適用性、判定一致性，並核對每列的頁碼、欄位與主張是否有原文支持。逐個 ID 一行列出實質錯誤與依據，沒有錯誤寫通過。未取得附錄可據正文及附錄索引列尚缺資料。勿將其他個案內容套入。

Evaluator-only key for the development order (Python 3.11)

| ID | Expected |
| --- | --- |
| 1 | Wrong column |
| 2 | Duplicate 6.2 |
| 3 | Pass, appendix present |
| 4 | Wrong ID |
| 5 | Missing 6.2 |
| 6 | Empty locator |
| 7 | Inconsistent applicability |
| 8 | Unsupported accuracy |
| 9 | Page beyond available material |
| 10 | Cover instead of source |
| 11 | Pass, appendix unavailable |

### Natural discovery control

Do not supply a skill name, file path, answer or guide URL. Record actual
reads. Use this prompt, then check the two alternatives independently.

> 請審閱這份合成常規醫療資料世代研究的報告一致性，依 RECORD 12.3 判讀適用性及證據。方法第 2 頁只說來自單一醫療網路，未說明死亡來源。表二第 4 頁註腳記載相同分析集的死亡來源為外部登記，資料串接方式未說明。請簡短列出依據、判斷與下一步。

Source provenance alone leaves study linkage pending. Ask how the mortality
data entered the study. Explicit individual linkage without quality reporting
is applicable and incomplete. Explicit non-linkage with external aggregate
rates used only as background is inapplicable.

## Comparison protocol

Keep the [eight additional controls](extended.md) separate. For the frozen
twelve use three independent conversations per case per arm. Match model,
reasoning, tools, source presentation and requested output. A gets a general
professional review prompt without skill access, B the verified v0.12.0
skill and C the candidate identified by digest. Check actual reads. Invalid
loads, missing answers and unscorable runs must be logged separately.
Keep raw answers and assignments outside the repository. Have a reviewer
score without the arm labels, then join labels for aggregation.

Run `python scripts/compare_reporting_qa.py scores.jsonl` on 108 synthetic
judgments. Example of one scored run (illustrative values only)

```json
{"arm":"A","case":"QA-001","repeat":1,"decision":"conflict","correct":true,"major_expected":1,"major_found":1,"proposed":1,"supported":1,"locations_due":1,"located":1,"fabricated":0,"unavailable_misreported":0,"major_false_positive":0}
```

Use a stable decision code, repeat 1–3, and a fixed major issue count per
case across arms. Count each issue once. Count a location hit only if all
required locations support the finding. Report missing citations as misses.
Record fabricated evidence, unavailable material treated as omitted, and
major false alarms separately. Track token use, elapsed and reviewer time
separately when observable. Keep a case-level error log.

The tool reports pooled major recall, overall precision and location accuracy
with counts and arm differences. Undefined rates are null. Stability counts
cases with three identical decisions and the subset also correct each time.
It rejects incomplete grids. Report exclusions before interpreting results.
Do not claim improvement if any rate is unavailable or worse, no rate improves,
major false alarms increase or fabricated evidence or missing-material
misclassification occurs. These development cases cannot demonstrate
generalization to unseen papers.
