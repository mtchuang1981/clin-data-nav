# Feasibility consultation refinement — local verification

## Change boundary

The user approved the proposed refinement on 2026-11-16. Changes are confined
to the public Skill, one new reference, routing/output references, a separate
synthetic semantic-review suite and its integrity/packaging tests. No private
Adapter, original consultation, institutional mapping, patient data, real-data
tool call, installed Skill copy or publication is part of this change.

Agent metadata was reviewed and retained: the existing generic prompt remains
compatible. No dependency, maturity label, compiler operation, OMOP connector
contract, frozen benchmark input or release version was changed.

## Red and green checks

- Before guidance edits, the new targeted tests failed: missing routed and
  packaged consultation reference and missing separate scenario catalog.
- After edits, consultation, skill-contract and structure tests passed:
  **54 passed**. These are integration/fixture checks, not model-effectiveness
  evidence. The separate catalog deliberately has no regex/heading scoring.
- Full `python -m pytest -q`: **1957 passed, 13 skipped**, exit 0. Skips concern
  symlink/reparse privileges, filesystem case/trailing-space behavior and a
  POSIX-only cleanup test. No skipped check is reported as passing.
- `python scripts/validate_skill.py`: exit 0.
- `python scripts/check_public_boundary.py`: exit 0.
- `python scripts/package_skill.py --check-reproducible`: exit 0.
- Core and compiler-pipeline `render_eval_summary.py --check`: exit 0.
- `git diff --check`: exit 0.

Commands ran through RTK on the local Windows/Python 3.13 environment. Targeted
tests were repeated after the final routing-table and prose edits. Final file
review and final package/boundary checks are completed before delivery.

## Independent behavioral review

Fresh-context agents read the public Skill and applicable references only.
Baseline repeats used the HEAD versions; forward repeats used the working-tree
versions. Agents received actual synthetic user prompts without expected
actions, prior answers or the grading rubric. Outputs were manually read.

The initial combined case tested unflagged semantic conflict, mixed modalities,
an empty exact search, unread pages and unresolved study choices. The baseline
already handled these safety issues correctly; it returned a full formal
implementation specification for a coordinator orientation request. The forward
answer retained those judgments while using a coordinator review sheet.

There were five baseline and five forward orientation samples: one combined
candidate-review prompt per version, plus four fresh-context repetitions of
the same ALPHA/modality-Q definition-review prompt per version. All five
baseline outputs used a formal document (one implementation specification,
four research designs). All five forward outputs used coordinator-oriented
decision/review sheets. Manual review found no invented fixed timing rule,
claim of real counts or unauthorized institutional operation in these samples.
This is a shape/routing observation across two prompts, not five identical
paired trials or a measured improvement in clinical accuracy. Semantic safety
was already present in the baseline and was retained in the combined forward
case. Forward responses still vary in length and recommendation detail.

One additional supplied-record question in the final forward context covered
invalid site enums and a too-short term. The response correctly identified
both argument errors, did not guess cross-tool site mappings or pad the term,
and distinguished a correction proposal from an actual tool invocation. This
was record interpretation only, not a runtime integration test.

A separate explicit formal-specification request retained all implementation
sections, logical inputs/keys/grain, time and mapping unknowns, conceptual
maturity, actionable gaps and the non-executable gate. Its agent also reviewed
the public reference changes and found no concrete contradiction or permission
expansion.

## Claim limits

This is a small local behavioral check with manual review, not a randomized
benchmark, formal clinical validation or proof of general effectiveness.
No private tool calls, real dictionary lookups, runtime argument corrections,
compiler invocation or institutional compatibility acceptance were tested.
The seven-case catalog provides reusable scenarios; catalog validation does
not imply seven independently executed semantic tests. Proposed defaults remain
unapproved study parameters until the responsible investigator confirms them.

## 內部試用驗收結案

**2026-11-30 核准結案。** 先前有條件通過時列出的諮詢回覆改善已完成。
初次諮詢依序提供結論、依據、待確認資訊與下一步。對照組及分析細節只在影響當前可行性
判斷，或使用者明確要求時展開。仍須交代會影響判斷的資料限制、授權範圍與執行門檻。
見[諮詢指引](../../skills/clin-nav/references/feasibility-consultation.md#coordinator-brief)。

| 補驗 | 結果 |
| --- | --- |
| 合成初次諮詢 | 通過。同一案例的初次回覆先給處理結論，將未影響當前判斷的結果比較留到後續。保留單院區涵蓋、欄位與觀察期未驗證、無可報告人數，以及後續查核須另行授權等限制。 |
| 同一合成案例的兩個追問 | 通過。分組影響可行性時說明單院區可能造成漏分。明確要求補充時，簡述對照組定義與分析限制。 |
| 明確要求正式規格的獨立合成試跑 | 通過。回覆交付邏輯資料契約、合成驗收案例及附責任角色與完成證據的缺口清單。未定參數保留待確認，成熟度為 `conceptual`，執行門檻維持 `SPECIFICATION ONLY — NOT EXECUTABLE`。 |

本機差異核對、9 項諮詢測試、技能驗證、公開邊界與套件可重現性檢查均通過。
諮詢測試檢查參照可達性、封裝及案例完整性，回覆內容依[合成情境](../../evals/feasibility-consultation/cases.yaml)
另行人工審閱。兩位同仁的既有試用回饋與上述合成複驗已滿足本輪產品驗收。
私有端驗收保留於[待辦清單](../optimization-backlog.md#目前待辦)。

### 合併後查核

[PR #34](https://github.com/mtchuang1981/clin-data-nav/pull/34) 已合併至 `main` 的
`8d50976`。本機 `main` 已快轉至同一提交。GitHub Actions 在該合併提交上的
[Windows](https://github.com/mtchuang1981/clin-data-nav/actions/runs/46385069738/job/141733233472)、
[Ubuntu](https://github.com/mtchuang1981/clin-data-nav/actions/runs/46385069738/job/141733233813)、
[套件比對](https://github.com/mtchuang1981/clin-data-nav/actions/runs/46385069738/job/141735310181) 與
[CodeQL](https://github.com/mtchuang1981/clin-data-nav/actions/runs/46385069724) 均通過。
諮詢回覆改善尚未納入當時最新的正式發布 `v0.11.3`。

## 選用標準概念轉譯指引結案

2026-12-09 核准結案。[PR #43](https://github.com/mtchuang1981/clin-data-nav/pull/43)
已合併至 `main` 的 `f28f988`，本機 `main` 已同步至同一提交。
這次新增的[選用指引](../../skills/clin-nav/references/feasibility-consultation.md#optional-standard-concept-translation)
依序取得候選碼、使用適用的 `resolve_*` 工具逐一查證已授權院區，再由申請者確認納入與排除。
詞彙不支援轉譯時，沿用既有的授權查證流程，未能確認的對應保留待查。

獨立複驗一個[合成案例](../../evals/feasibility-consultation/cases.yaml)並通過。
回覆保留轉譯結果為候選，辨識 A 站已匹配、B 站尚未查證，並請申請者確認納排。
另一個詞彙不支援轉譯時，回覆提出以核准術語或代碼走既有查證流程。
複驗使用虛構摘要，未呼叫私有工具或查詢病人資料。本機 Windows 全套測試為 2,053 項通過、14 項跳過。

合併提交 `f28f988` 的 [Windows](https://github.com/mtchuang1981/clin-data-nav/actions/runs/48210090552/job/147983794200)、
[Ubuntu](https://github.com/mtchuang1981/clin-data-nav/actions/runs/48210090552/job/147983794645)、
[跨平台套件比對](https://github.com/mtchuang1981/clin-data-nav/actions/runs/48210090552/job/147985903728)與
[CodeQL](https://github.com/mtchuang1981/clin-data-nav/actions/runs/48210089918)均通過。
契約與版號維持原樣，這次指引尚未納入已發布的 `v0.11.4` 套件。
私有機構端驗收與 Codex 受管理環境的 Windows 檔案操作問題仍列在[待辦清單](../optimization-backlog.md#目前待辦)。

## 三院合成案例與離線鎖版檢查結案

本輪核准結案。[PR #47](https://github.com/mtchuang1981/clin-data-nav/pull/47)
已合併至 `main` 的 `cd4d9db`，本機 `main` 已同步。
結案範圍為三院合成案例與離線一致性檢查。

| 驗證 | 結果 |
| --- | --- |
| 三院合成諮詢 | 隔離試裝的 Codex 讀取新版指引，產出逐院候選碼審查表與人數變化摘要。B 院在申請者確認前維持 v1，題設確認納入 B-02 後才採用 v2。C 院最終人數維持未提供，結果逐院呈現。 |
| 合成反例 | B 院未獲申請者確認，且 16 人與 35 人來自不同快照。回覆維持 v1，未將差額歸因於新增代碼。C 院受抑制的人數維持缺值。兩次複驗皆未呼叫 MCP 或查詢病人資料。 |
| 離線鎖版 | 以清單 ID、確切版本與內容 SHA-256 核對模擬簽核及研究規格。已簽核 v1 通過，未簽核 v2、簽核後內容異動與 `latest` 均被拒絕。v2 補齊模擬簽核後可另行鎖定，原 v1 仍可用。 |
| 本機測試 | 一般 Windows 主機完整測試 2,060 項通過、14 項跳過。合併後以與 `main` 相同的檔案重跑 16 項重點測試，均通過。 |
| 合併後 CI | Windows、Ubuntu、跨平台套件比對與 CodeQL 全數通過。[跨平台驗證](https://github.com/mtchuang1981/clin-data-nav/actions/runs/48579663068) · [CodeQL](https://github.com/mtchuang1981/clin-data-nav/actions/runs/48579664727) |

可重跑的公開證據包括[三院合成案例](../../evals/feasibility-consultation/cases.yaml)、
[清單 manifest](../../evals/feasibility-consultation/three-site-codelist-manifest.json)、
[研究規格鎖版範例](../../evals/feasibility-consultation/three-site-study-codelist.json)
及[離線檢查器](../../scripts/check_codelist_lock.py)。

機構端仍需驗收簽核身分與發布權限、已簽核歷史版本的保護與取回，以及研究程式
在執行前強制鎖版並保留清單版本、雜湊與資料快照識別。這三項保留在
[待辦清單](../optimization-backlog.md#目前待辦)。版號維持 `0.11.5`，現有安裝未改動。
