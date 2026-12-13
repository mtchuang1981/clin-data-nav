# Reporting and reproducibility review

Use the selected depth, header, language and existing section names. Put findings
in the evidence table, research bias and validation gaps, or implementation
validation gaps as appropriate. Respect access, disclosure and execution gates.
Use only material supplied or authorized for review. Reviewing a report grants
no permission to query, disclose or run anything.

## Return a decision someone can check

Identify document type, version, design, evidence scope and unavailable material.
Lead with up to three consequential gaps and the minimum evidence to resolve
each. For a complete review include all selected rows, even if unsupported.
For explicit item IDs return just those rows and state the coverage limit.
For a topic include the relevant parent and extension IDs even in a brief
answer. For example, review drug exposure timing under STROBE 7, RECORD 7.1
and RECORD-PE 7.1.c together. Identify the exposure definition, coding rule,
window rationale and left boundary separately. Dispensing cannot prove intake.
Use one row per source and item. Reuse locators across overlapping items.

| Guideline/version and ID | Applicability | Finding | Document and locator | Missing evidence and next step | Reproducibility impact |
|---|---|---|---|---|---|

Use present (已具備) for fully supported reporting, partial (部分具備) for
incomplete evidence, missing (尚缺資料) for unobserved evidence with a reason,
and not applicable (不適用) with a justification. Cite exact supplied page,
section, table or file. Never fabricate a locator. Distinguish an unavailable
appendix or an excerpt from a confirmed omission. For conflicting accounts
show both locations and mark unresolved. For protocols assess plans, label
future results stage-inapplicable and list what to revisit at completion.
Avoid total scores and conclusions about study validity from reporting alone.

## ClinNav QA — evidence and consistency

Keep the published inventory and its four findings intact. Label additional
checks as ClinNav QA. For focused requests check only relevant claims. For a
full review compare the abstract, methods, results, figure labels, captions,
table cells, footnotes and available supplements. State any unreadable parts,
including images missing from extracted text. Never imply you inspected them.

1. Check applicability per row, even when the introduction gives a caveat.
   Use applicable (適用), pending (待確認) or inapplicable (不適用). If a
   trigger is unclear, use pending with missing, state the condition and ask
   for the minimum evidence. One network does not establish whether records
   were linked. Naming an external source alone does not establish linkage
   for this study, even in the same analysis set. For RECORD 1.3, 6.3 and
   12.3, if only provenance is known, use pending with missing. Ask whether
   data were already integrated, separately linked or used only in aggregate.
   If study linkage is explicit, assess its reporting even if details are
   missing. Explicit non-linkage can justify inapplicability.
2. Record evidence separately as supported (明確支持), not reported within
   inspected material (已查範圍未報), unavailable (未取得), explicitly not
   performed (明示未執行) or conflicting (來源衝突). A missing appendix is
   unavailable. Explicit non-performance establishes what was not done,
   without establishing poor validity. When new material arrives revise only
   affected findings, naming the new evidence and prior uncertainty.
3. For each factual claim check the supporting passage at the cited document
   version, page and section or exact table row, column and note. Confirm the
   subject, quantity, denominator and context. A valid page number alone
   cannot support a claim. Flag unsupported numbers, distinguish a reported
   result from a recomputation and never fill gaps with plausible values.
4. Compare like with like. Check for the same analysis set, selection stage,
   exposure, comparator direction, outcome, time window, model and adjustment.
   Compare inclusion rules using a counterexample when they differ. Separate
   index event, date selection and follow-up. Distinguish input estimates,
   transformations and interpretation scales. Request the formula and
   assumptions if unclear. Do not certify an unseen formula or infer a
   calculation error from wording alone.
5. Cite both locations. Distinguish compatible differences, unresolved
   comparisons and direct contradictions. Give each distinct issue one
   stable ID (e.g. QA-1), shared across rows. Name the evidence needed to
   resolve it. Keep a reporting gap separate from a missing prerequisite
   for reproduction. Do not turn a recommended diagram into a requirement.

Use concise annotations in the existing table. If structured QA is requested,
add a separate qa-v1 record per issue with fields `issue_id`, `items`,
`applicability`, `evidence_status`, `locations`, `claim`, `support`,
`next_step` and `reproduction_impact`. Do not silently convert pending to
inapplicable for older consumers.

For an explicit load audit only, record the observed host, entry and guide
paths or redacted identifiers, manifest version, verified hashes, and whether
the guide was automatically discovered, explicitly requested or supplied
externally. Mark unavailable facts not verified. Matching installed files
alone cannot establish which guidance was read.
Use only a verified release `*.manifest.json` as the package manifest.
The file `agents/openai.yaml` describes the interface. If the release
manifest is unavailable, leave the manifest path, version and hashes unknown.
Never infer release identity from an entry or folder name.
Keep issue applicability separate from checklist applicability. When the
design is unknown, leave design-dependent item applicability pending.

### Extended checks for full reviews or on request

Lead with up to three consequential issues. Keep details under ClinNav QA
(ClinNav 延伸檢查) and cross-reference issue IDs from the published items.

- Trace HR, RR and OR from the original estimate to any transformed value
  and its interpretation. Match the CI level, test, sidedness, reference
  group, denominator and precision before comparing a P value with a CI.
  Check rounding and model differences before flagging discrepancies.
  Ask for unrounded output if displayed precision could change the decision.
- For an E-value distinguish the input scale from the reported sensitivity
  scale. Ask for the point estimate, confidence limits, limit nearest the
  null, event frequency over follow-up, conversion assumptions and formula
  or software settings. A stated transformation may explain different labels
  without establishing that the calculation was correct.
  See [EValue documentation](https://search.r-project.org/CRAN/refmans/EValue/html/evalues.HR.html).
- Trace eligibility in execution order. Test AND, OR and negation with the
  smallest distinguishing record. Check how missing values are handled
  before asserting equivalence. Reconcile counts before and after each
  exclusion. Check each window boundary, date tie, first eligible event,
  time zero and start of follow-up by group. An index event alone cannot
  rule out time-related bias. Separate a missing rule from a known violation.

## Published reporting inventory

For a complete review reconcile IDs once per selected checklist, including
inapplicable rows. Local inventory counts with subitems are STROBE 34,
RECORD 13, RECORD-PE 14 (61 rows). Omit totals unless verified against the
returned rows. These counts describe coverage, never quality.

Source links checked 2026-12-12. These are prompts for review. Check the
original wording when needed and distinguish material actually consulted
from suggested references. Use the design-specific [STROBE 2007](https://www.strobe-statement.org/checklists/)
for cohort, case-control or cross-sectional studies. Add [RECORD 2015](https://equator-network.org/reporting-guidelines/record/)
for observational research with routinely collected health data. Add
[RECORD-PE 2018](https://equator-network.org/reporting-guidelines/record-pe/)
for non-interventional pharmacoepidemiology using those data. A drug covariate
alone does not trigger PE. For uncertain designs state pending applicability,
ask only what changes selection and review supported items. For other designs
route to relevant guidance. Use each extension alongside its parent items.
Treat the [RECORD update](https://equator-network.org/reporting-guidelines/under-development/record/index.html)
as under development until a final replacement is verified.

| Source and item | Evidence to locate |
|---|---|
| STROBE 1a | Design identified in title or abstract |
| STROBE 1b | Balanced abstract of methods and findings |
| STROBE 2 | Rationale and background |
| STROBE 3 | Objectives and prespecified hypotheses |
| STROBE 4 | Key design elements early in report |
| STROBE 5 | Setting, locations, dates and study periods |
| STROBE 6a | Eligibility and selection, cohort follow-up, case and control ascertainment and rationale, or survey sampling |
| STROBE 6b | For matching, criteria and group counts or controls per case |
| STROBE 7 | Roles, definitions and diagnostic criteria for variables |
| STROBE 8 | Measurement sources, methods and comparability across groups |
| STROBE 9 | Measures addressing bias |
| STROBE 10 | Study size rationale |
| STROBE 11 | Quantitative variable handling and grouping rationale |
| STROBE 12a | Analysis methods including confounding control |
| STROBE 12b | Subgroup and interaction methods |
| STROBE 12c | Missing data methods |
| STROBE 12d | Cohort attrition, case-control matching or cross-sectional sampling adjustment |
| STROBE 12e | Sensitivity methods |
| STROBE 13a | Participant counts through selection and analysis |
| STROBE 13b | Reasons for losses at each stage |
| STROBE 13c | Consider participant flow diagram |
| STROBE 14a | Participant characteristics, exposures and confounders |
| STROBE 14b | Missing counts per variable |
| STROBE 14c | Cohort follow-up duration and total time |
| STROBE 15 | Cohort events over time, case-control exposure distributions or cross-sectional outcomes |
| STROBE 16a | Crude and adjusted estimates, precision and adjustment rationale |
| STROBE 16b | Cut points for categories |
| STROBE 16c | Absolute risk over a useful interval when relevant |
| STROBE 17 | Other analyses including subgroup and sensitivity results |
| STROBE 18 | Findings linked to objectives |
| STROBE 19 | Bias direction, magnitude and imprecision |
| STROBE 20 | Cautious interpretation considering multiplicity and other evidence |
| STROBE 21 | Generalizability |
| STROBE 22 | Funding sources and roles including parent study |
| RECORD 1.1 | Routine data type and database names where possible in title or abstract |
| RECORD 1.2 | Region and period in title or abstract when applicable |
| RECORD 1.3 | Linkage identified in title or abstract where relevant |
| RECORD 6.1 | Population selection codes and algorithms or reason unavailable |
| RECORD 6.2 | Selection validation references or methods and results of unpublished validation |
| RECORD 6.3 | Consider diagram with linked counts by stage |
| RECORD 7.1 | Codes and rules for exposures, outcomes, confounders and modifiers or disclosure limits |
| RECORD 12.1 | Investigator access to the underlying database population |
| RECORD 12.2 | Cleaning procedures |
| RECORD 12.3 | Linkage level, method and quality assessment |
| RECORD 13.1 | Selection flow including quality, availability and linkage filters |
| RECORD 19.1 | Secondary-use limitations including misclassification, residual confounding, missingness and eligibility changes |
| RECORD 22.1 | Access arrangements for protocol, data and code within restrictions |
| RECORD-PE 4.a | Specific design features and multiple designs |
| RECORD-PE 4.b | Recommend a diagram of exposure, washout, lag, observation and covariate periods |
| RECORD-PE 6.1.a | Entry order, indication restriction and repeat entry |
| RECORD-PE 7.1.a | Development of drug exposure definition |
| RECORD-PE 7.1.b | Sources of medication exposure |
| RECORD-PE 7.1.c | Exposure windows, rationale and left truncation or censoring |
| RECORD-PE 7.1.d | Rationale for attributing events to exposure histories |
| RECORD-PE 7.1.e | Dose and duration in risk attribution where relevant |
| RECORD-PE 7.1.f | Comparator selection and justification |
| RECORD-PE 7.1.g | Handling multiple relevant treatments |
| RECORD-PE 8.a | Care system, prescribing context and record generation |
| RECORD-PE 12.1.a | How analysis assumptions were assessed |
| RECORD-PE 12.1.b | Rationale for multiple designs, features or approaches |
| RECORD-PE 19.1.a | Database capture of relevant drug exposure |

## ClinNav suggestions — use only relevant modules

Keep these findings separate from published item IDs.

### AI-assisted steps

For each step record tool/model, available version and date, purpose, input
category, intended use, proposed output, tool verification, human acceptance
or edits, independent check and result, with locators. Distinguish candidates
from verified matches and from adopted codes. Use unknown for absent details
and cite explicit non-use separately. Summarize sensitive inputs by category.
Omit identifiers, credentials, raw private prompts and restricted text.

### Protocol to actual run

Compare expected and observed values with a locator on each side. Use the
approved protocol and amendments effective at execution, analysis specification,
codelist ID/version/SHA-256, code revision, snapshot and run/output record.
Follow explicit references across independent numbering systems. For each
relationship report consistent (一致), different (差異) or unverifiable
(無法確認). Require run evidence to establish actual use. A permitted old pin
can be consistent. A changed digest under the same version is a discrepancy.
Stop affected use on a digest mismatch and explicitly report the hold until
the artifact and run provenance are reconciled. Retrieval supports historical
traceability. Check withdrawal and reuse policy
separately before any rerun. Check a study pin only for execution or a pinned
workflow. Use the existing codelist rules in `feasibility-consultation.md`.

### Definition validity

By variable, site, period and algorithm version, separate code mapping from
validation against a clinical reference standard. Identify source population,
local versus external evidence, denominators, measures and uncertainty where
available. Flag missing values and transfer limitations. Never infer clinical
validity from a match, sample size or a different site's performance.

### Distributed analysis

Compare sites on coverage and observation window, population and unit,
definitions, program and snapshot, exclusions, missingness, suppression and
local execution and aggregation methods. State comparable (可比較) when aligned,
conditionally comparable (限條件比較) with the exact restrictions, or
indeterminate (不可判定) when evidence is insufficient. Identify the common
window without extrapolating. Keep suppressed, absent and zero counts distinct.
Report pooling permission separately. Require authorization, overlap handling
and an appropriate agreed method before aggregation.

Verify issuer scope by site, version and action against independent authority
evidence. Even with matching hashes, reject out-of-scope evidence before any
query and produce no analysis output. Stop affected operations on missing or
conflicting prerequisites. In a document review explain the required stop
without claiming a runtime control was tested.
