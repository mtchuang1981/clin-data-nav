# Output Depths and Learning Paths

Choose one output depth before responding. The choice changes the deliverable,
not the global authority, evidence, public/private-boundary, or execution-gate
rules.

An initial coordinator request to review how to handle an unresolved
feasibility consultation is orientation: use `quick explanation` and the four
content parts in `feasibility-consultation.md`. A request for a formal count
specification, mapping, validation or execution readiness keeps its formal
depth. The brief does not claim a complete contract or change execution gates.

## Selection Decision Table

| If the user asks for | Choose | Do not add by default |
|---|---|---|
| A definition, comparison, or first orientation | `quick explanation` | A source-ranking table, study-design plan, or implementation details. |
| Initial coordinator review of an unresolved feasibility consultation | `quick explanation` | A completed contract or execution-readiness claim. |
| Sources, standards, implementation literature, or conflict resolution | `evidence navigation` | A full study design or implementation-ready specification. |
| Study framing, PICO, estimand, RWD/RWE fitness, bias, or diagnostics | `research design` | An executable institutional program. |
| Mappings, derivations, validation rules, metadata, or implementation readiness | `implementation specification` | Executable code until the execution gate is met. |

When cues conflict, route by the requested deliverable, not by isolated words:

| Mixed-cue request | Route |
|---|---|
| Review implementation literature, provenance, reuse terms, or authority conflicts, even for code optimization or refactoring | `evidence navigation` |
| Produce a cited public profile with a DOI or dated source snapshot | `evidence navigation` |
| Define or validate a phenotype and distinguish standard, local, and research layers | `research design` |
| Explain causal-design work when an optional collaborator is available, unavailable, or incompatible | `research design` |
| Convert settled evidence into mapping, derivation, validation, or execution-readiness requirements | `implementation specification` |

Honor an explicit safe choice. Otherwise choose the least sufficient depth that
fully answers the request.
Only when ambiguity would materially change the deliverable, ask one concise question.
The current-response-v1 repository checks follow these defaults. Historical
benchmark fixtures preserve their original formatting.
For `quick explanation`, keep the selected
depth internal and use natural short prose unless the user requests a format.
For every formal depth, print exactly one `Output depth: ` line. Offer a deeper
depth only as an optional follow-up.

Before sending the response, fill each applicable slot in the selected shape.
For evidence navigation, include source identity, provenance, access or network
status, reuse constraints, and unreviewed gaps. For research design, include
the data and claim boundary. Causal work also includes readiness, estimand,
analysis plan, and data limitations. For implementation specifications,
include governing authority, the logical contract or mapping checklist,
maturity, live-metadata and fixture gaps, and the execution-gate decision.

For research and implementation, use the actionable gaps contract defined once
in `evidence-output-template.md`. Keep unknowns, failures and pending approvals
distinct. Name safe next steps and responsible roles.
State work still possible.
Do not add that mandatory table to quick or evidence-navigation answers.

## Common Header for Formal Deliverables

Use this compact header before the mode-specific sections for evidence
navigation, research design, and implementation specification:

```text
Output depth: [one approved depth]
Decision: [direct answer or routing decision]
Confirmed facts: [supported facts]
Assumptions: [assumptions, or "None"]
Limitations: [known limits]
Sources actually consulted: [reviewed sources, or "Current request only"]
```

Never list a planned, suggested, or merely discovered source as consulted.

## Quick Explanation

Use natural short prose for a beginner definition or comparison. Give the
direct answer, expand named acronyms, explain why it matters in context, and
include one or two material confusions or limits. Do not print the output-depth
label, common header, or fixed headings unless the user requests that format.
Do not add an Evidence table, Data contract, Code maturity, research plan, or
implementation mapping.

## Evidence Navigation

Required shape:

```text
## Search scope
[claim, decision, and boundaries]

## Authority-ordered route
[governing sources first; discovery leads labelled]

## Evidence table
[source, authority, provenance, applicability, and limitation]

## Conflicts and unreviewed gaps
[conflicts, limitations, and sources not yet reviewed]
```

Use for source discovery or authority resolution. Search results and snippets
are leads, not reviewed evidence. Do not add a Data contract or Code maturity
section.

## Research Design

The required shape below remains the default `legacy-v1` shape. Only when
`research-bilingual-v1` is explicitly selected, use the exact heading pairs in
`research-heading-contract.json` for the five required sections. The shared
reference is the authoritative alias list. This option does not translate
common headers, other output depths, or the optional `Handoff status`.

Required shape:

```text
## Primary intent and design route
[descriptive, predictive, causal-comparative, measurement, or phenotype route]

## Design fields and time anchors
[PICO-informed or design-appropriate fields, time zero, and follow-up where relevant]

## Data suitability and claim boundary
[fitness, intended use, and RWD/RWE boundary where relevant]

## Bias and validation gaps
[bias, confounding, missing-design, and validation gaps]

## Analysis or diagnostics
[planned methods and diagnostics]

## Handoff status
[optional downstream status when applicable]
```

Use for design framing without implying a complete SAP, causal result, or
executable institutional analysis. Do not add a full Data contract, Code
maturity, or Execution gate section.

## Implementation Specification

Required shape:

```text
## Governing evidence
[decision, governing artifact, and applicability]

## Data contract
[grain, keys, joins, coverage, types, time anchor, terminology, missingness,
precedence, lineage, and acceptance fixtures]

## Code maturity
[one existing maturity label]

## Validation gaps
[each unmet condition]

## Execution gate
[met or unmet]
SPECIFICATION ONLY — NOT EXECUTABLE
```

Use for implementation-ready requests. Without a versioned Adapter, current
metadata, parameters, and fixtures, retain the specification-only marker and
do not produce code-shaped placeholders.

## Learning Paths

### learn the terms

**Route:** CDISC → SDTM → ADaM → protocol/SAP → implementation evidence.

**Prerequisites:** A clinical-trial term or decision you want to understand.

**First safe prompt:** “What is SDTM, and how does it relate to ADaM?”
**Expected depth:** `quick explanation`.

**Cannot prove:** A study's local mappings or implementation readiness.

**Next:** Use evidence navigation to locate governing and implementation
sources.

### assess the evidence

**Route:** research intent → PICO-informed fields → RWD fitness → RWE claim →
TTE readiness only when causal-comparative.

**Prerequisites:** A scoped question, intended use, and known data-source type.

**First safe prompt:** “Which governing sources should I review before framing
a comparative RWD study?”
**Expected depth:** `evidence navigation`, then `research design` when framing
the study.

**Cannot prove:** Causal validity, data fitness, or a completed analysis.

**Next:** State the study question and design constraints.

### prepare an implementation

**Route:** public evidence → logical data contract → approved Adapter → live
metadata → fixtures → executable or validated status.

**Prerequisites:** A defined decision, governing evidence, and authorized
access to any institution-owned inputs outside this public repository.

**First safe prompt:** “Prepare a logical derivation specification and list the
metadata required before implementation.”
**Expected depth:** `implementation specification`.

**Cannot prove:** An executable local program without approved current
metadata and passing fixtures.

**Next:** Supply the approved Adapter, live metadata verification, parameters,
and fixtures for execution-gate review.
