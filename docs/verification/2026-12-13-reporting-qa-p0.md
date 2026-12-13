# P0 reporting QA development check — 2026-12-13

[Replay instructions and evaluator controls](../../evals/reporting-review/qa-v1/README.md)

## Scope and provenance

Codex CLI 0.172.0 ran in fresh read-only conversations with project-level
copies of the Skill extracted from locally built ZIPs. All 27 members of each
build matched their manifests. The baseline matched the published v0.12.0
digests. The working build kept the project version unchanged. Identify the
builds by digest rather than the version field alone.

| SHA-256 | v0.12.0 | P0 before audit clarification |
| --- | --- | --- |
| ZIP | `cc055b5a27cd2a6e3cd8b1def9789c16d6c9d3fffa50c67c7b1a7ce05008fb6b` | `d878c5c2b357967f4f678d65efec746041971893d6393d33aaba18f13761c55a` |
| Manifest | `18327daf5d6db6426fbc84d72e8dcd13a82c3709f0816fd4315cc5aa121de21b` | `1eb98b7a2ab57b75a1c6036770223d79759e81c25e795668b85a00c848270795` |
| SKILL.md | `178b9cbe0c673e1718232e9024732d7a13a6858cddaa7794806254505174cb23` | Unchanged |
| references/reporting-review.md | `afafa3e90ecdb634781d847704aa782f2f75a2d71508526fa0dbcb32cea513df` | `861e8c3fa4413eb07f33035422f2ff33b46b6c2a7b0b5f3c44c85ab1ba957db2` |

## Observations

- The structure check detected six of eight injected faults. The two validly
  formatted faults required the synthetic oracle. With that oracle, all eight
  failed as intended. Both the self-test and generated model input were
  byte-identical on repeat execution.
- Explicitly requested reviews used identical prompts for the baseline and
  pre-clarification build. Each read the local entry and review guide. Both batches
  distinguished conflicting and equivalent eligibility rules (001–002),
  unknown and distinct denominators (003–004), missing and explicitly absent
  validation (005–006), unresolved and explained scale changes (007–008),
  absent and uncertain linkage (009–010), incomplete date selection (011)
  and a same-model discrepancy (012). The P0 response gave a concrete
  counterexample on 001. The baseline described the differing sets.
- Both builds identified all eight injected faults plus the adjacent-column
  error. Both accepted the complete appendix and the correctly qualified
  missing appendix. No false positives appeared on those two controls.
- A natural-language request named RECORD 12.3 but supplied no skill name
  or path. An intermediate build inconsistently treated an external source as
  proof of linkage. After clarifying provenance versus linkage, the same
  prompt produced pending applicability. A separate three-way check returned
  pending, applicable but incomplete, and inapplicable respectively. Command
  logs showed project entry and guide reads.

## Final local build and replay

- ZIP `fba38119106c4cb0c1a62e3d194f97babdf9e827d600cff8ec4b67697633529a`
- Manifest `011594a354f0f86f566c0c175593b3936162a324032ea709985ff302ee28d304`
- Review guide `ccabcfbb764cfa6df2a677adc0ed9b6ca7066c5f8a4e584bcb2b3b38ef9c53b2`
- Entry unchanged. The evaluator verified all 27 extracted files externally.

An explicit structured review initially misidentified `agents/openai.yaml`
as a manifest. The guide now distinguishes interface metadata from release
evidence. Replay with no release manifest inside the project used this prompt.

> 請用 $clin-nav 審閱合成稿件，並輸出 qa-v1 結構化 JSON 紀錄。方法第 2 頁要求至少兩次就診才納入，圖一第 5 頁寫同一分析集同一階段只需一次就診，沒有執行紀錄。請檢查兩處是否一致，說明重現限制。另列本次載入佐證，未觀察到的版本與雜湊請留為未知。

After removing the Markdown fence, JSON parsing confirmed nine issue fields,
pending checklist applicability and null manifest path, version and hashes.
The response flagged both locations and left the executed rule unresolved.
The session also read a host startup skill outside the project. This was
a development check without strict isolation.

On the final build the two batches again matched all 12 core decisions
and identified all eight mutations plus the adjacent-column error. Both
valid controls passed. Review of the answers was manual. The offline
checker evaluates fixed cells independently of these model responses.

The exercise used synthetic text, including descriptions of figures. It did
not test image extraction. These are development observations from batched
prompts, not independent blinded trials. Tool use could vary, the underlying
model configuration was not pinned, and the evaluator knew the expected
answers. The results establish no accuracy advantage over the prior release
or a general prompt. No institution or real manuscript was evaluated.
