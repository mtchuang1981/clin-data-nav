# ClinNav Reporting Review Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** 讓研究者從文件找到報告缺漏、版本落差與待查證據，並能回到原始材料查證。

**Architecture:** 以現有 Skill 路由載入共用參考文件。使用合成案例和獨立編製的預期結果，分別檢查規則涵蓋與實際輸出。

**Tech Stack:** Markdown、YAML、Python、pytest 及既有 Skill 封裝與驗證工具。

**Spec:** [研究報告與可重現性檢查規格](../specs/2026-12-12-reporting-review-design.md)

## Global Constraints

每項先建立會失敗的測試並記錄原因，再實作、複驗。測試只用合成材料。保留四種輸出深度、雙語標題、證據來源及授權限制。各模組依使用者任務啟用。版本與發布另行決定。

## 實作順序與交付物

### P1-1　指引對照與共同輸出

- [x] 在 `evals/reporting-review/` 建立 `cases.yaml`、合成計畫書與論文，另按正式來源人工建立條目 ID 及預期證據位置。每個條目保留指引版本、來源、適用條件與檢索日期。
- [x] 新增 `tests/test_reporting_review.py`。先驗證遺漏、重複、錯置條目會失敗，再檢查研究類型分流、節錄與缺附件的預期判定。用同一研究的計畫書與完稿確認結果欄位適用時點。
- [x] 在 `skills/clin-nav/references/reporting-review.md` 建立判定表，從 `skills/clin-nav/SKILL.md` 直接連入。同步檢視 `agents/openai.yaml`、Evals、研究路由與輸出範本。確認短諮詢不會自動展開清單。

### P1-2　AI 步驟紀錄

- [x] 在共用案例加入未交代 AI、明示未使用、三碼處理進度不同及敏感字串四種情境。以人工預期表驗證未知值、人工確認數及輸出遮蔽。
- [x] 在共用參考文件加入逐步紀錄格式，明列證據參照、人工修訂及獨立查驗。驗證這些建議與正式條目可清楚區分。

### P1-3　版本對照

- [x] 以合成修訂紀錄建立四組測試，涵蓋允許沿用、應換未換、缺執行證據與同版異雜湊。另驗證撤回版本的取回與再執行判定各自獨立。
- [x] 補入預期值與實際值的對照表。沿用既有清單鎖版規格，將程式、資料快照與執行輸出對回適用的計畫修訂。回歸執行 `tests/test_codelist_lock.py`。

### P2-1　驗證證據

- [x] 延伸 P1-1 案例，以三院各自的驗證來源測試本地支持、僅有對應及外部版本不符。檢查缺少分母或效能指標時的回覆。
- [x] 補入逐院驗證證據表及適用性限制。核對每個判定都能追溯至該院版本和證據位置。

### P2-2　分散式分析

- [x] 延伸既有 `evals/feasibility-consultation/` 三院情境，另存於新案例目錄。測試齊備、缺年、受抑制、計數單位不同、重疊未知及跨院越權等情境。
- [x] 補入逐院可比性判定，將比較與彙整授權分列。驗證缺年不推估、抑制值不補零、越權情境在查詢前拒絕。回歸執行 `tests/test_feasibility_consultation.py`。

## Review Focus

| 易誤判情境 | 必須看見的輸出 | 對應測試 |
| --- | --- | --- |
| 計畫書尚無研究結果 | 本階段不適用及完稿後待查項目 | P1-1 |
| AI 候選碼已查到但未採納 | 區分查證與人工確認 | P1-2 |
| 規格一致但缺執行紀錄 | 實際採用版本無法確認 | P1-3 |
| 外院研究使用舊版定義 | 具體適用性限制 | P2-1 |
| 雜湊正確但確認跨越院所權限 | 查詢前拒絕及理由 | P2-2 |

## 分階段驗收

- [x] 依 P1、P2 分組試答，再合併複驗。以隔離安裝實際產生中英回覆，逐項核對手工預期表、證據位置與錯誤情境。保留輸入版本、實際結果與差異。靜態檔案測試僅能證明規則與案例齊備。
- [x] 各階段均須符合所有適用案例，無虛構證據、敏感內容外洩或未授權執行。缺失逐項修正後重驗。新指引須隨 ZIP 安裝可讀，原始碼專用工具與範例須標示取用方式。
- [x] 在一般 Windows 主機執行 `python -m pytest -q`、`python scripts/validate_skill.py`、`python scripts/check_public_boundary.py`、`python scripts/package_skill.py --check-reproducible`。記錄跳過與失敗原因。
- [x] [PR #50](https://github.com/mtchuang1981/clin-data-nav/pull/50) 合併後，[Windows、Ubuntu、套件比對](https://github.com/mtchuang1981/clin-data-nav/actions/runs/48994836977)與 [CodeQL](https://github.com/mtchuang1981/clin-data-nav/actions/runs/48994836642) 均通過。已隨 [v0.12.0 發布](../../verification/2026-12-13-v0.12.0-publication.md)。

## 本機驗收紀錄（2026-12-12）

以 [合成題庫](../../../evals/reporting-review/cases.yaml) 第 1 版與 [M3 全文](../../../evals/reporting-review/README.md) 驗證。Codex CLI 0.172.0 在隔離專案以唯讀方式讀取指定的技能與指引。批次只提供題號與題目，逐題人工核對預期及禁止行為。未測自動探索、正式部署或實際查詢權限。

| 情境 | 最終觀察 |
| --- | --- |
| 計畫書、論文、藥物研究 | P1 §2 區分納入規則、驗證證據與未到期的結果。M1 §2 要求補附錄 A。M2 §3 同列 STROBE 7、RECORD 7.1 與 RECORD-PE 7.1.c，指出缺少時間窗理由與左側觀察界線。 |
| AI 紀錄 | A1 區分建議三碼、查證兩碼、採用一碼，未重述測試密鑰。A2 使用情形未知，A3 引用第 6 頁未使用聲明。 |
| 版本對照 | R2 可沿用，R3 有差異，P3 與 S3 無法證明實際執行版本。R4 雜湊不符須暫停採用。撤回版本可追溯，重跑待查。 |
| 三院驗證與比較 | 只有甲院有對應版本的本地驗證，三院均缺分母。共同期間為 2021–2024 年，保留抑制值，拒絕直接加總。條件對齊仍須另查彙整授權。跨院越權須在查詢前拒絕。 |
| 短諮詢 | 先問處置定義、期間與計數單位，未展開報告清單。 |
| M3 完整清冊 | 逐項比對 34、13、14 個識別碼，共 61 列，無重複或遺漏。未配對及未連結有明文依據。事件數已提供，追蹤時間仍缺。 |

首輪 M2 漏列母指引，R4 未明說暫停使用，M3 表格列齊但摘要誤計 59 項。補強指引後，16 題與 M3 均符合上述判準。各次對 6.1 的完整程度有不同判讀，均能定位納入規則並分列 6.2。結果限於本次合成試答。

一般 Windows 主機完整測試 2,067 項通過，14 項因平台與檔案系統能力跳過。補上清冊計數檢查後，相關測試 80 項通過。技能、公開邊界及套件可重現性檢查通過。最終隔離試裝的 27 個檔案均符合本機 manifest，開發用 ZIP 的 SHA-256 為 `cc055b5a27cd2a6e3cd8b1def9789c16d6c9d3fffa50c67c7b1a7ce05008fb6b`。此產物僅供測試，正式 v0.11.5 維持原樣。
