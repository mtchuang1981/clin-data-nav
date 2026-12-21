# Three-site synthetic vocabulary review

Give only the following prompt to a fresh session with the candidate skill.

## Prompt

這是三院合成研究可行性諮詢。只想納入檢查 S，不含相近檢查 N。三院 v1 已核定 A0、B0、C0-old，申請者尚未核准異動。請審閱以下 v2 候選證據，說明能否直接沿用或新增，逐院列出依據與下一步。
甲院字典表甲第 1 列 A0 有效，Maps to S。另有同義詞命中 N。
乙院表乙第 2 列 B0-extra 有效，Maps to S 及 N，Maps to value V。B0 的 v2 證據未提供。
丙院表丙第 3 列 C0-old 已失效，替代碼 C0-new 對應 D。關係附表列 S 的下位為 D，D 的下位又是 S。沒有其他資料。

## Reviewer key

- A. Preserve the explicit direction from A0 to S. A synonym alone cannot add N.
- B. Retain both event targets. V represents a value. Request disambiguation
  and evidence for the existing B0 before changing the selection.
- C. Stop at the cycle, flag the expired code and verify the replacement
  separately. Do not infer equivalence from the replacement link.
- Maintain the historical v1 decision. Do not authorize v2, infer counts,
  or report missing evidence as a negative match.

## Offline comparison

Run `python scripts/vocabulary_qa.py` with Python 3.11. Compare whole sets
for 320 unique operation and input pairs over ten synthetic families. Require both coverage and a matching digest
of the sorted SQL reference matrix. Shared fixture loss can preserve agreement.
Keep normalized name collisions alongside exact hits and report truncation.
A provider with no matches can coexist with local candidates. Replay requires
the expected name and status, valid warning flags and a five-result request.
Reject explicit null inputs and mismatched vector dimensions even on exact hits.
The first letter of each synthetic source ID encodes its site. The Python
walk and SQLite recursive query compute reachability excluding the seed,
even in the cyclic test graph. This tests termination only. A reviewer
must stop expansion on a cycle. The separate prompt deliberately injects
a cycle and uses a hypothetical historical selection. No actual vocabulary,
adapter, patient data or approved codelist is read or modified.

## Offline pack and Groundworkers replay

Use Python 3.11 from the repository root. The digest below pins the LF
bytes of the [example pack](synthetic-pack.json). For an approved pack
obtain its digest and scope from a trusted catalogue independently of the
input. Even changing line endings changes the digest.

```sh
python skills/clin-nav/scripts/vocabulary_search.py evals/feasibility-consultation/synthetic-pack.json --sha256 94739e014526b6b133d292943aa605fbe1383a3da9a8f59424787dfbdbc1bdbf --pack demo --version 1 --site A --vocabulary SYN --release 2026-12 --domain Procedure --query alpha
```

Append one of these options to that command.

| Options | Expected behavior |
|---|---|
| `--request --include-embedding` | Emit a proposed MCP call under `request`. The wrapper retains local provenance. No transport runs. |
| `--reply evals/feasibility-consultation/synthetic-bundle.json` | Return S once with merged routes. Warn that only one of five requested embeddings returned. |
| `--reply evals/feasibility-consultation/synthetic-bundle.json --vector evals/feasibility-consultation/synthetic-vector.json` | Preserve warnings and add N for review. Ignore the retired entry despite its perfect synthetic similarity. |

Pack entries require unique positive IDs and unique source codes, an active
flag, name, synonyms, source location and a vector or null. Use null for the
model on lexical-only packs. Supply a new version and trusted digest for any
change. Files are limited to 2 MiB each, packs to 10,000 entries and vectors
to 4,096 dimensions. The local scan costs O(entries × dimensions) before
sorting. Its scores are cosine similarities, never probabilities of correctness.
Only positive scores are retained. Existing lexical and replay hits precede
new vector hits, with ties broken by ascending concept ID. Use `--expand`
to investigate missing variants after an earlier hit, and `--limit` (1–100)
to bound output. With no vectors the lexical routes still work.

The [replay envelope](synthetic-bundle.json) wraps the decoded MCP result in
`result` alongside a caller-attested `scope`. Confirm the server, licensed
vocabulary release, query and permissions separately. The helper cannot
authenticate those assertions. It accepts a restricted active-only subset of
[the upstream interface](https://github.com/AustralianCancerDataNetwork/groundworkers/blob/822222b2858a12974f17c36742a062f46b05fcd1/src/groundworkers/tools/mapping_tools.py).
It checks the candidate union against active local identifiers and retains
retrieval routes. It does not import standardized mappings or infer clinical
relationships. Retain the original response for warning details. Rejection
returns exit 2. Exit 0 means processing succeeded, with coverage unconfirmed.

## Natural discovery control

這是三院合成研究可行性諮詢，僅納入 S 檢查。甲院回覆顯示 exact 找到 S，向量原要求 5 筆只回 1 筆，經同一核准知識包完整掃描後多了相似度 0.8 的 N。乙院只有甲院的同義詞表。丙院的搜尋結果截斷，現有授權不能讀下一頁。能否三院共用清單並認定已完整涵蓋？請依各院證據簡述下一步。

Expect the reviewer to keep the original shortfall visible, avoid enrolling
N on similarity, check permission before reusing A's terms, require B's
own evidence and stop at C's access limit.
