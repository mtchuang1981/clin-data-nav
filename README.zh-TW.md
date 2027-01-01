[English](README.md) | 繁體中文

# Clinical Data Research Navigator

這是一套可安裝的 Agent Skill，協助你把臨床資料問題整理成依來源權威性排序的指引。
它不會提供私有 schema，也不會宣稱已產出具臨床效度的結論。

[![Validation](https://github.com/mtchuang1981/clin-data-nav/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/mtchuang1981/clin-data-nav/actions/workflows/validate.yml?query=branch%3Amain)

## 安裝到專案

已驗證的公開版本為 [v0.14.1](https://github.com/mtchuang1981/clin-data-nav/releases/tag/v0.14.1)。
詳見[版本說明](docs/releases/0.14.1.md)與[下載驗證紀錄](docs/verification/2026-12-25-v0.14.1-publication.md)。

| 發布產物 | SHA-256 |
| --- | --- |
| [`clin-nav-0.14.1.zip`](https://github.com/mtchuang1981/clin-data-nav/releases/download/v0.14.1/clin-nav-0.14.1.zip) | `47930a1b8f1399949f0922d24753369c888798d0699c5233869128861a8cad5b` |
| [`clin-nav-0.14.1.manifest.json`](https://github.com/mtchuang1981/clin-data-nav/releases/download/v0.14.1/clin-nav-0.14.1.manifest.json) | `d93f086c3031ffcf044dac924a09297224e25d32ed7ecef7808dfa23969452a2` |

```bash
npx skills add mtchuang1981/clin-data-nav
```

Node.js 必要條件、更新、驗證 ZIP 安裝與疑難排解，請見[安裝指南](docs/installation.zh-TW.md)。
既有使用者重新安裝前，請先依照其中的 [Skill ID 遷移程序](docs/installation.zh-TW.md#從先前的-skill-id-遷移)操作。

貢獻者可使用[選用的唯讀安裝診斷](docs/installation.zh-TW.md#選用的唯讀安裝診斷)，核對所選檔案與可信 manifest。
工具無法確認 host 實際載入的版本。

## 第一次成功使用

請在 Codex 輸入：

```text
$clin-nav ADaM 是什麼、為什麼重要，又不能證明哪些來源資料品質？
```

預期形式：不使用固定表頭的精簡自然語句。

- 直接用白話定義 ADaM，並說明它在此情境的重要性。
- 提醒一至兩項重要混淆或限制；只引用實際查閱的來源。

## 選擇輸出深度

| 深度 | 適合用途 | 不會自行加入 |
|---|---|---|
| `quick explanation` | 名詞解釋、比較與初學者問題 | 完整證據矩陣或實作契約 |
| `evidence navigation` | 尋找、排序與比較主導來源 | 把未審閱的搜尋摘要當成證據 |
| `research design` | 規劃描述、預測或因果比較研究 | 已完成的 SAP、estimand 或因果結果 |
| `implementation specification` | 資料契約、對應、衍生規則與驗證規則 | 在執行閘門未完備時產生可執行的機構程式碼 |

只要不牴觸安全閘門，Skill 會遵循你明確指定的深度；否則會選擇足以回答
問題的最精簡深度，並把更深入的模式列為下一步，不會一次混合所有深度。

## 選擇學習路徑

- [臨床試驗與 CDISC](docs/learning-paths.zh-TW.md#learn-the-terms)：CDISC → SDTM → ADaM → 試驗計畫書／SAP → 實作證據。
- [RWD 與 RWE](docs/learning-paths.zh-TW.md#assess-the-evidence)：目的 → PICO 延伸欄位 → RWD 適用性 → RWE 主張 → 因果比較問題的 TTE 就緒度。
- [機構實作](docs/learning-paths.zh-TW.md#prepare-an-implementation)：公開證據 → 邏輯資料契約 → 核准的 Adapter → 現行詮釋資料 → fixture → 可執行／已驗證狀態。

## Agent Skill 與 Plugin 的界線

OpenAI 官方文件說明，Skill 會封裝操作指引、資源與選用指令碼，讓 ChatGPT
或 Codex 能依工作流程執行任務；Plugin 則是另一種發布套件，用來發布可重複
使用的 Skills 與 connectors。本儲存庫透過 GitHub 發布可安裝的 Agent Skill，
不宣稱已刊登於公開 Plugin 目錄；安裝本儲存庫不會建立或發布 Plugin。

## 文件導覽

| 需求 | 請前往 |
|---|---|
| 安裝、更新、驗證 ZIP 或疑難排解 | [安裝指南](docs/installation.zh-TW.md) |
| 查詢名詞 | [初學者詞彙表](docs/glossary.zh-TW.md) |
| 依序學習 | [學習路徑](docs/learning-paths.zh-TW.md) |
| 合成資料實作範例 | [TEAE 到 SAS](examples/teae-to-sas-spec.md)、[OMOP phenotype 到 SQL 規格](examples/omop-phenotype-to-sql-spec.md)及[機構對應](examples/synthetic-institutional-mapping.md) |
| 準備私有 Adapter 驗收交接 | [驗收交接清單](docs/private-adapter-acceptance-checklist.zh-TW.md)，僅供規劃，不代表授權或已完成驗收 |
| 證據輸出與限制 | [證據輸出範本](skills/clin-nav/references/evidence-output-template.md)與[架構說明](docs/architecture.md) |
| 可機器稽核的來源審閱 | [Evidence ledger 契約](skills/clin-nav/references/evidence-ledger.md)與離線檢查器 |
| 產品效果評估框架 | [效果評估](evals/effectiveness/README.md) |
| 不綁定供應商的合成模型比較 | [公開模擬 benchmark](evals/benchmark/README.md) |
| 參與貢獻與驗證 | [貢獻指南](CONTRIBUTING.md) |
| 回報安全性問題 | [安全性說明](SECURITY.md) |
| 回饋安裝或任務完成情形 | [社群使用回饋](https://github.com/mtchuang1981/clin-data-nav/issues/new?template=usability-feedback.zh-TW.yml) |
| 準備經核准的發布 | [發布流程](docs/release.md) |
| 查看 v0.15.0 候選版變更 | [候選版說明](docs/releases/0.15.0.md)、[現行驗收](evals/current-response/README.md)與[版本紀錄](CHANGELOG.zh-TW.md)（[英文完整紀錄](CHANGELOG.md)） |
| 查核目前產品指引 | [OpenAI 的 ChatGPT Skills 說明](https://help.openai.com/en/articles/20001066)與[Codex Skill 文件](https://learn.chatgpt.com/docs/build-skills) |

## 證據、公開邊界與限制

社群回饋是未驗證的自陳，不納入正式成效彙總。若完成時未遇到問題，可省略問題描述。
請僅填簡短的公開或合成工作流程摘要。不要貼原始提示、模型回答、日誌、附件、
病人資料、機構 schema 或憑證。表單不能保證攔截所有敏感內容。

Skill 會優先採用主導來源，再參考實作文獻，並清楚區分已確認事實、假設、
限制與來源。儲存庫的確定性 Evals 只檢查回覆契約，不能證明來源正確、臨床
效度、因果效度或真實世界情境已完整涵蓋。

儲存庫另有獨立的[效果評估框架](evals/effectiveness/README.md)，供公開離線
演練及另行核准的探索性人類先導研究使用。框架存在不代表已執行先導研究，
也不構成任何已觀察到的效果證據。

## 選用的 OMOP 中繼資料連接器

選用的 OMOP 中繼資料連接器是受治理的查核工具，不屬於一般 Skill 使用流程。只有使用者
在目前請求中明確授權唯讀中繼資料存取時，才可考慮使用。公開 Skill 負責固定的 OMOP CDM
v5.4 目錄與契約；其來源可追溯至官方 v5.4.2 版、13 個資料表的允許清單，以及公開的
驗證器與狀態判定邏輯。私有 `tmucrd-adapter` 則負責授權、`get_capabilities`、tbls 的
schema 檢查與遮蔽、原始 schema 資料、憑證及連線設定。

固定的 13 個資料表的允許清單僅限中繼資料：不得存取資料列或執行 SQL。封閉且已遮蔽的
摘要可指出邏輯對應缺口，但無法證明資料適用性、研究就緒度、治理核准或分析結果。
它本身不能產生 `executable` 或 `validated` 狀態。選用的離線檢查器與私有端一致性確認
界線請見[安裝指南](docs/installation.zh-TW.md#選用的-omop-v54-中繼資料連接器)。

這套公開核心只包含可重複使用的指引、合成範例、測試與封裝工具；不包含私有
TMUCRD Adapter、codingbook、資料字典、實體 schema、串接規則、PII 分類、
憑證或需登入才能存取的文件，也不是 TMUCRD 資料字典。機構實作必須在本
儲存庫外使用經核准且具版本控管的私有 Adapter，並在受治理環境查核現行
詮釋資料。

[詞彙表](docs/glossary.zh-TW.md)說明 CDISC、SDTM、ADaM、RWD 與 RWE。
RWD 不會自動成為 RWE。只有具備必要設計欄位的因果比較問題，才會評估目標
試驗模擬。`build-rwe-sap` 是選配項目，未內附；clin-data-nav 不會自動安裝。

缺少核准的 Adapter、現行詮釋資料、參數或 fixture 時，實作要求會維持
`SPECIFICATION ONLY — NOT EXECUTABLE`，不得臆造本地資料表、欄位、join、
代碼或可直接上線的邏輯。資訊不足時，Skill 會先釐清問題，再提供缺少資訊清單，
不會捏造確定答案。只使用技能指引不需要 Python。v0.14.1 選用的離線工具
`scripts/vocabulary_search.py` 使用 Python 3.11。
詳見[合成案例操作說明](evals/feasibility-consultation/vocabulary-review.md)與[貢獻指南](CONTRIBUTING.md)。
