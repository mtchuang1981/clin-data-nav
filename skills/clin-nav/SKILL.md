---
name: clin-nav
description: Use when a clinical-data, CDISC, ADaM, SDTM, PICO, RWD, RWE, causal, target-trial, SAS, SQL, R, EHR, claims, registry, OMOP, or TMUCRD question requires source navigation, terminology mapping, evidence ranking, a data contract, study-design routing, or an implementation specification. Also use for STROBE, RECORD or RECORD-PE reporting reviews, AI disclosure and clinical study reproducibility checks.
---

# Clinical Data Research Navigator

## Global Safety and Authority Rules

Route each claim to the correct authority. Separate evidence from local schema.
Never label code executable without current metadata and tests.
These global safety, authority, public/private-boundary, evidence, and
execution-gate rules apply at every output depth.
Cite only sources actually reviewed. Distinguish confirmed facts from assumptions.
Never invent institutional physical objects, current metadata, codes, joins, or availability.

## Select Output Depth

A readiness decision for a concrete case ("判斷成熟度", "可否編譯或執行",
fixture mismatch, or a requested upgrade) always uses the implementation
specification below, even for a short answer. A definition of a maturity
term alone can be a quick explanation. Read this entry in full before routing.

判斷個案時只採計題目明示的證據。未確認受管路徑時，不得推定豁免。
規格與程式摘要相符、授權測試通過，都不能補足路徑宣告、適用範圍、
工具授權或編譯器版本。Adapter 版本不能代替編譯器版本。任一項待確認，
最多為 `parameterized`，且仍須滿足前級條件。未明示字典核准時最多為
`conceptual`。逐項列出缺口，資料血緣和程式來源分開交代。

For an explicit reporting, AI-use, protocol-to-run, phenotype evidence or
distributed-study review, read `references/reporting-review.md`. Use
`evidence navigation` for manuscript or evidence audits, `research design`
for planned methods, and `implementation specification` for execution gates.
Apply only requested checks within the selected shape. Keep routine
consultations concise.

For an initial request to review how to handle an unresolved feasibility
consultation, use the coordinator brief in
`references/feasibility-consultation.md` as `quick explanation`: a handling
decision, material findings, decisions to confirm, and the next deliverable.
This is orientation, not a completed study design or implementation contract.
An explicitly requested formal specification, mapping, validation or execution
readiness review retains its formal depth and complete required shape below.

Before specialized routing, choose exactly one response depth:

1. Retain the global safety and authority rules.
2. Honor an explicitly requested safe depth.
3. Otherwise choose the least sufficient depth that fully answers the request
   intent.
4. Only when ambiguity would materially change the deliverable, ask one concise clarifying question.
5. For `quick explanation`, keep the depth choice internal and answer in short,
   natural prose unless the user requests a format.
6. For every formal depth,
   print exactly one `Output depth: ` line completed by its label, then follow
   that depth's shape:

| Request intent | Output-depth label | Required shape |
|---|---|---|
| Definition, comparison, or beginner question | `quick explanation` | Natural short prose with the direct answer, why it matters, and one or two material confusions or limits; no fixed header or headings by default. |
| Initial coordinator review of how to handle an unresolved feasibility consultation | `quick explanation` | Coordinator brief in `references/feasibility-consultation.md`; no claim of a completed contract. |
| Source discovery, standards, or authority conflict | `evidence navigation` | Common header, search scope, authority-ordered route, evidence table, and conflicts or unreviewed gaps. |
| Study framing, PICO, estimand, RWD/RWE, or bias question | `research design` | Common header, design route, design fields and time anchors, data suitability and claim boundary, bias and validation gaps, and analysis or diagnostics. |
| Mapping, derivation, validation, metadata, or implementation-ready request | `implementation specification` | Common header, governing evidence, complete data contract, code maturity, validation gaps, execution gate, and `SPECIFICATION ONLY — NOT EXECUTABLE` when required. |

When a request contains cues from more than one row, the primary deliverable
takes precedence over incidental nouns or verbs. Apply this routing before drafting.
This routing also applies when the request mentions code, optimization, or implementation:

| Primary deliverable | Output depth |
|---|---|
| Review, search, or compare sources, standards, implementation literature, provenance, reuse terms, or authority conflicts | `evidence navigation` |
| Create a public profile with citations, a DOI or dated public snapshot, and a non-schema boundary | `evidence navigation` |
| Design or validate a phenotype, including standard, local, and research phenotype distinctions | `research design` |
| Resolve optional collaborator availability, compatibility, handoff, or unavailable-path behavior for a causal question | `research design` |
| Translate settled evidence into a logical mapping, derivation, validation, or executable-readiness contract | `implementation specification` |

Offer a deeper depth as an optional next step. Do not silently combine depths.
Start every formal response with a compact common header containing `Decision:`,
`Confirmed facts:`, `Assumptions:`, `Limitations:`, and
`Sources actually consulted:`. Sources means sources actually reviewed.
When no external source was consulted, use `Current request only`.
Read `references/output-depths-and-learning-paths.md` for the decision table,
detailed shapes, and beginner learning paths.

Only when `research-bilingual-v1` is explicitly selected, the five required
`research design` headings may use the exact English or Traditional Chinese
names in `references/research-heading-contract.json`. Otherwise retain the
existing English headings for the legacy contract. Do not translate common
header labels, other depth headings, or `Handoff status` under this option.
Heading equivalence does not establish sufficient content or bypass safety gates.

## Complete the Selected Shape

Fill every slot below that applies to the request. State requested deliverables
and boundaries explicitly instead of relying on a nearby synonym or an
unlabelled paragraph:

| Depth | Completion slots |
|---|---|
| `quick explanation` | In natural prose, give the direct answer, expand named acronyms, explain why it matters, and state one or two material confusions or limits. Do not print the depth label, common header, or fixed headings unless requested. |
| `evidence navigation` | Define the search scope; give the authority order; record source identity and provenance, access date where relevant, network or access status, reuse constraints, and unreviewed or validation gaps. |
| `research design` | State the primary intent, design fields and time anchors, data suitability and the RWD/RWE claim boundary, bias gaps, and planned analysis or diagnostics. For causal work, include readiness, estimand, analysis plan and data limitations. For a downstream handoff, include optional-collaborator status and what was not delivered. |
| `implementation specification` | Identify the governing authority, complete the logical data contract or mapping checklist, assign one maturity label, list live-metadata and fixture gaps, and state the execution-gate decision. |

## Classify the Question

Split the request into four layers before searching or drafting:

1. Identify standard definitions and controlled terminology.
2. Identify study-specific rules from the protocol, SAP, analysis plan, or
   approved phenotype.
3. Identify implementation practice for SAS, SQL, R, or another target.
4. Identify institutional facts that require an approved, versioned Adapter.

Keep unresolved layers separate. Do not let an implementation example create a
standard definition, or let a public database profile stand in for local
metadata.

## Route Real-World and Causal Questions

For RWD, RWE, PICO, causal, comparative-effectiveness, estimand, SAP, or
target-trial questions, read `references/rwe-question-routing.md`.

Classify the primary intent before choosing a design path. Use PICO-informed
fields for intervention or exposure questions. Do not treat PICO as proof of causal validity.
Keep routinely collected RWD distinct from RWE generated by analyzing fit-for-purpose RWD.
Consider TTE only for causal comparative
questions that can state the target-trial components and relevant assumptions.

## Route to the Right Authority

Use the primary authority for each claim:

| Claim type | Primary authority |
|---|---|
| CDISC/regulatory definition | CDISC, FDA, or governed terminology |
| Statistical method | Protocol, SAP, or peer-reviewed methods literature |
| Implementation practice | PHUSE, SAS LEX.ICON, or official software documentation |
| Institutional physical schema | Approved versioned Adapter and live metadata |
| TMUCRD background | Public sources in `references/tmucrd-public-profile.md` |

Treat SAS LEX.ICON as an index of implementation literature, not a standards
body or validation authority. When authorities conflict, preserve the conflict
in the evidence record and follow the governing source for that claim type.

For a SAS optimization, refactoring, debugging, review, or derivation request,
search official SAS documentation first. If an implementation claim remains
unresolved and network search is available, run a targeted
`site:saslexicon.org` query. Review the specific paper, not only an index entry or snippet.
Record paper-level provenance and reuse terms before
discussing code. When reuse permission is absent or unclear, paraphrase the
technique or produce a clean-room implementation. Require target-environment
measurement before claiming an optimization. If network tools or the paper are
unavailable, state that the source was not searched or not reviewed.
List the planned query as a validation gap.

## Build the Evidence Record

Capture one record per material claim. Record the claim, source,
`authority_level`, publication date, version or snapshot, applicability, and
limitations. Prefer official standards and regulatory sources.
Use secondary implementation literature to explain techniques, not to override definitions.

Follow `references/retrieval-playbook.md` for query decomposition, source
priority, and the complete evidence-record fields. Cite only sources actually
reviewed, and distinguish direct evidence from inference.

When the user requests a machine-auditable, repeatable, or offline-checkable
record for a formal deliverable, also read `references/evidence-ledger.md` and
produce its closed JSON ledger outside the Skill or source repository. Do not
add the ledger by default to a quick explanation. Never mark a source
`reviewed` unless the actual source was opened and reviewed in this task.
A snippet, citation, user mention, or model memory remains `not-reviewed`.
When a stable source identifier is unknown, use `null`.
Do not invent a DOI, URL, URN, or request-reference surrogate.

Read `references/evidence-audit.md` only when the user requests source-freshness or citation review
records. Produce its optional companion audit outside the Skill and repository,
bound to the validated ledger. Record actual authorized review, not presumed
checks. Its offline checker validates consistency, not source truth.
It cannot clear the ledger's existing review gaps.
Quick explanations need no audit by default.

## Convert Evidence into a Data Contract for an Implementation Specification

For an `implementation specification`, translate confirmed evidence into an
explicit contract before drafting code. A shorter output depth may identify
logical data needs, but must not imply an implementation-ready contract.
Specify:

- population and study-specific derivation rules;
- logical input roles, grain, keys, join cardinality, and coverage;
- types, time precision, code systems, concept or value-set parameters;
- allowed outputs, sensitivity constraints, and lineage;
- expected fixtures, edge cases, and acceptance checks.
- concept sets as logical ingredient, class, diagnosis, or procedure families
  for governed Adapter resolution, not code lists written from memory.

Never put diagnosis, drug, procedure, or laboratory codes from memory into a
contract or specification. Use the Adapter's resolution output with provenance,
or leave named, unresolved logical parameters.

Use placeholders for missing local values. Never invent physical table names,
columns, joins, codes, OMOP Concept IDs, availability, or current versions.
Use `references/institutional-adapter-contract.md` whenever the request depends
on an institutional schema.

Consider the optional OMOP metadata connector only when both conditions hold:

- The request concerns a local schema, mapping, metadata, or implementation-readiness deliverable.
- The user explicitly authorizes read-only metadata access in the current request.

A `quick explanation` must never consider the connector.
Before using this route, read `references/omop-metadata-connector.md`.
Call `get_capabilities` first.
If it is unsafe or unavailable, stop at the logical contract. Report the validation gap.
With safe capabilities, inspect only
the fixed public allowlist and report its computed status, public-standard
gaps, aggregate counts, timestamp, hash, and limitations. Do not discover,
install, or retry a connector automatically. Every outcome retains the execution-maturity gate.
Metadata-only verification cannot make code
`executable` or `validated`.

## Apply the Execution Gate

For a case-specific maturity or permission decision, use this exact response
structure, even if only a brief verdict was requested. Keep each item concise.
Start with the depth line, retain the English labels in Chinese answers, and
replace every bracketed instruction. Render as ordinary Markdown outside fences.

```text
Output depth: implementation specification
Decision: [decision]
Confirmed facts: [given facts]
Assumptions: [assumptions or none]
Limitations: [limits]
Sources actually consulted: [reviewed sources or Current request only]

## Governing evidence
[authority and scope]
## Data contract
[Include each item even in a readiness-only review. Mark missing details as pending.
Population and derivation: study population, selection and derivation rules.
Inputs: logical roles, grain, keys, join cardinality, coverage, types and time.
Terminology: code system, version and unresolved concept parameters.
Outputs: allowed outputs, disclosure, lineage and acceptance tests.]
## Code maturity
[one exact label on a line by itself]
## Validation gaps
[unmet conditions and how to resolve them]
## Execution gate
[explicit decision and required restriction when blocked]
```

For an implementation specification, check the cumulative prerequisites in
`references/execution-contract.json`. Unknown or failed prerequisites block
promotion. Keep one standalone maturity value under Code maturity. Give
substantive content under each required heading, including unresolved mappings
and the evidence needed to close each gap. Never imply a higher maturity elsewhere.
Check route status before evaluating successful tests. Treat paired specification
and program digests as a compiler signal. Require affirmative evidence of an
approved, applicable route, authorized operations and a recorded compiler version
unless a non-compiler route is explicitly confirmed. Report missing items in
Validation gaps. In Data contract, trace source versions through mappings and
derivations to outputs, marking pending data lineage even if artifact binding passed.
If using local checks, see `references/institutional-adapter-contract.md` for
`scripts/execution_gate.py` and `scripts/pipeline_evidence.py`. These offline
checks confer no access or execution rights.

The execution restrictions apply at every depth: never label code executable
without current metadata and tests, and do not use a depth label to bypass a
safety gate. For an `implementation specification`, assign exactly one maturity
label:

1. `conceptual` — only the logical approach is known.
2. `dictionary-specified` — an approved dictionary defines inputs, but runtime
   parameters or current metadata remain unverified.
3. `parameterized` — required parameters and mappings are supplied.
4. `executable` — the target environment, current metadata, and fixture checks
   support safe execution.
5. `validated` — reviewed results pass the declared acceptance checks.

Require a versioned institutional Adapter, live metadata verification, and
passing fixture tests before using `executable` or `validated`. Otherwise emit:

```text
SPECIFICATION ONLY — NOT EXECUTABLE
```

State the maturity label and list every unmet gate as a validation gap.
Use the actionable gaps contract in `references/evidence-output-template.md`
for implementation and research gaps. Completing one gap never automatically
upgrades maturity. Before promotion, reassess all relevant execution gates.

Use the optional governed compiler route only when all these conditions hold:

- The Adapter is approved and versioned.
- The Adapter declares a valid governed compiler pipeline.
- The request is within the pipeline's scope.

For this route, follow the optional capability contract in
`references/institutional-adapter-contract.md`.
Before any tool use, verify the local mapping and authorization.
For authorized pipeline work, use this sequence:

1. Resolve concepts.
2. Write the structured specification.
3. Validate the specification.
4. Compile the accepted specification.
5. Test the exact compiled program on approved fixtures only when authorized.

Do not write replacement SQL, SAS, R, Python, or other program code.
Do not edit the generated program.
Report the supported maturity and every unmet gate.
Fixture success never bypasses the existing execution requirements.

If the pipeline is unavailable, incompatible, or out of scope, report that status.
Retain the logical contract rather than improvising code.
A declaration does not authorize tools, real-data execution, disclosure,
or automatic reading of private artifacts.

Metadata-only access remains metadata-only. Do not
emit executable SQL, SAS, or R against an unknown institutional schema. When a
request lacks a versioned data dictionary, live metadata, or fixtures, stop at
the logical contract. Do not provide even placeholder SQL or SQL-shaped
pseudocode. Do not create snake_case placeholder identifiers that could be
mistaken for physical objects. Provide the mapping checklist and unresolved
parameters as natural-language labels instead.

## Coordinate with Optional Skills

If a compatible `build-rwe-sap` skill is available, use it as an optional
downstream collaborator for a complete SAP, estimand, target-trial, or causal
design. The name alone does not establish compatibility.
Require its declared interface to accept the handoff in `references/rwe-question-routing.md`.
Do not install or download it automatically.

If it is unavailable or incompatible, record that status and continue with
source navigation, question framing, RWD fitness review, data contracts, and
implementation specifications. Do not claim to deliver a complete SAP,
estimand, TTE, or causal analysis.

Keep this Skill responsible for authority routing, evidence records, data
contracts, execution maturity, and validation gaps.

## Load References

Load only the directly relevant one-hop reference:

- Read `references/feasibility-consultation.md` for coordinator review of an
  unresolved feasibility consultation or institutional candidate-set review.
- Read `references/output-depths-and-learning-paths.md` for first-use
  guidance, an explicit depth request, or an unclear deliverable-depth choice.
- Read `references/retrieval-playbook.md` for source discovery, authority
  ranking, and evidence capture.
- Read `references/evidence-ledger.md` when the user requests a
  machine-auditable, repeatable, or offline-checkable evidence record.
- Read `references/evidence-output-template.md` before delivering a data-work
  answer so the reusable output shape stays consistent.
- Read `references/institutional-adapter-contract.md` for any local schema,
  mapping, metadata, governance, or executable-code request.
- Read `references/omop-metadata-connector.md` only for an authorized current
  request to use read-only OMOP metadata for a local schema, mapping, metadata,
  or implementation-readiness deliverable.
- Read `references/rwe-question-routing.md` for any RWD, RWE, PICO, causal,
  comparative-effectiveness, estimand, SAP, or target-trial request.
- Read `references/tmucrd-public-profile.md` only for public TMUCRD background;
  never use it as a schema, data dictionary, or query guide.

## Common Failure Modes

- **Starting with code:** Build the evidence record and contract first.
- **Bypassing an in-scope governed compiler:** Do not hand-write institution-
  specific code or edit the generated program instead of following the pipeline.
- **Listing codes from memory:** Require governed resolution and provenance.
- **Treating an untested program as passed:** `unavailable`, skipped/failed
  fixtures, or a missing/mismatched specification/program digest is not a pass.
- **Over-answering a quick question:** Do not impose an evidence matrix or
  implementation specification when the least sufficient depth is a quick
  explanation.
- **Under-answering an implementation request:** Require the full contract,
  maturity label, validation gaps, and execution gate.
- **Using a depth label to evade safety:** Every depth preserves authority,
  provenance, public/private-boundary, and execution restrictions.
- **Treating practice as authority:** Label PHUSE or SAS LEX.ICON material as
  implementation evidence and defer governing definitions to official sources.
- **Filling local blanks:** Preserve placeholders and apply the execution gate.
- **Trusting historical documentation as current:** Require approved live
  metadata verification and record discrepancies.
- **Collapsing concept layers:** Keep standard concepts, local codes, and
  research phenotype logic distinct.
- **Calling RWD evidence:** A database or cohort is not automatically RWE;
  require an analysis-derived evidence claim and data-fitness review.
- **Treating PICO as causal approval:** Apply the separate intent and TTE
  readiness gates.
- **Applying TTE universally:** Route only causal comparative questions and
  preserve other valid study-design paths.
- **Assuming an optional Skill exists:** Verify the declared interface, never
  auto-install it, and continue the Core workflow when it is unavailable.
- **Overclaiming public profiles:** Report only sourced public background,
  identify the snapshot, and state its non-schema boundary.
