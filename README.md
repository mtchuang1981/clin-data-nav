English | [繁體中文](README.zh-TW.md)

# Clinical Data Research Navigator

This installable Agent Skill turns clinical-data questions into source-ranked guidance.
It does not supply private schemas or claim validated clinical conclusions.

[![Validation](https://github.com/mtchuang1981/clin-data-nav/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/mtchuang1981/clin-data-nav/actions/workflows/validate.yml?query=branch%3Amain)

## Install in a project

Verified public release: [v0.14.1](https://github.com/mtchuang1981/clin-data-nav/releases/tag/v0.14.1).
See the [release notes](docs/releases/0.14.1.md) and
[download verification record](docs/verification/2026-12-25-v0.14.1-publication.md).

| Release asset | SHA-256 |
| --- | --- |
| [`clin-nav-0.14.1.zip`](https://github.com/mtchuang1981/clin-data-nav/releases/download/v0.14.1/clin-nav-0.14.1.zip) | `47930a1b8f1399949f0922d24753369c888798d0699c5233869128861a8cad5b` |
| [`clin-nav-0.14.1.manifest.json`](https://github.com/mtchuang1981/clin-data-nav/releases/download/v0.14.1/clin-nav-0.14.1.manifest.json) | `d93f086c3031ffcf044dac924a09297224e25d32ed7ecef7808dfa23969452a2` |

```bash
npx skills add mtchuang1981/clin-data-nav
```

See the [installation guide](docs/installation.md) for Node.js prerequisites, updates, verified ZIP installation, and troubleshooting.
Existing users should follow its [Skill ID migration procedure](docs/installation.md#migrate-from-the-previous-skill-id) before reinstalling.

Contributors may use the [optional read-only installation diagnosis](docs/installation.md#optional-read-only-installation-diagnosis) to compare selected files with a trusted manifest.
It cannot confirm the host's loaded version.

## First success

Enter this prompt in Codex:

```text
$clin-nav What is ADaM, why does it matter, and what does it not prove about source-data quality?
```

Expected shape: a short natural-language answer without a fixed header.

- A direct plain-language definition and why ADaM matters in context.
- One or two material confusions or limits; cite only sources actually consulted.

## Choose an output depth

| Depth | Use it for | It does not silently add |
|---|---|---|
| `quick explanation` | Definitions, comparisons, and beginner questions | A full evidence matrix or implementation contract |
| `evidence navigation` | Finding, ranking, and comparing governing sources | Unreviewed search snippets presented as evidence |
| `research design` | Framing descriptive, predictive, or causal-comparative studies | A completed SAP, estimand, or causal result |
| `implementation specification` | Data contracts, mappings, derivations, and validation rules | Executable institutional code when the execution gate is incomplete |

Unless it conflicts with a safety gate, the Skill honors an explicit depth request.
Otherwise, the Skill selects the least intensive depth that fully answers the
request and offers a deeper next step instead of combining every depth.

## Choose a learning path

- [Clinical trials and CDISC](docs/learning-paths.md#learn-the-terms): CDISC → SDTM → ADaM → protocol/SAP → implementation evidence.
- [RWD and RWE](docs/learning-paths.md#assess-the-evidence): intent → PICO-informed fields → RWD fitness → RWE claim → TTE readiness when causal-comparative.
- [Institutional implementation](docs/learning-paths.md#prepare-an-implementation): public evidence → logical data contract → approved Adapter → live metadata → fixtures → executable/validated status.

## Agent Skill and Plugin boundary

OpenAI's documentation says a Skill packages instructions, resources, and
optional scripts so ChatGPT or Codex can follow a workflow. A Plugin is a
separate distribution package for reusable Skills and connectors. This
repository distributes an installable Agent Skill from GitHub and does not
claim a public Plugin-directory listing. Installing it does not create or
publish a Plugin.

## Documentation

| Need | Go to |
|---|---|
| Install, update, verified ZIP, or troubleshooting | [Installation](docs/installation.md) |
| Definitions | [Beginner glossary](docs/glossary.md) |
| Guided progression | [Learning paths](docs/learning-paths.md) |
| Synthetic worked examples | [TEAE to SAS](examples/teae-to-sas-spec.md), [OMOP phenotype to SQL specification](examples/omop-phenotype-to-sql-spec.md), and [institutional mapping](examples/synthetic-institutional-mapping.md) |
| Prepare a private Adapter acceptance handoff | [Acceptance checklist (Traditional Chinese)](docs/private-adapter-acceptance-checklist.zh-TW.md); planning only, without access authorization or a conformance claim |
| Evidence shape and limitations | [Evidence output template](skills/clin-nav/references/evidence-output-template.md) and [architecture](docs/architecture.md) |
| Machine-auditable source review | [Evidence ledger contract](skills/clin-nav/references/evidence-ledger.md) and offline checker |
| Product-effectiveness evaluation framework | [Effectiveness evaluation](evals/effectiveness/README.md) |
| Provider-neutral synthetic model comparison | [Public simulation benchmark](evals/benchmark/README.md) |
| Contribute and validate | [Contributing](CONTRIBUTING.md) |
| Report a security concern | [Security](SECURITY.md) |
| Share a safe installation or task-completion self-report | [Community usability feedback](https://github.com/mtchuang1981/clin-data-nav/issues/new?template=usability-feedback.yml) |
| Prepare an approved release | [Release process](docs/release.md) |
| Review v0.15.0 candidate changes | [Candidate notes](docs/releases/0.15.0.md), [current checks](evals/current-response/README.md) and [changelog](CHANGELOG.md) |
| Check current product guidance | [OpenAI Skills in ChatGPT](https://help.openai.com/en/articles/20001066) and [Codex Skill documentation](https://learn.chatgpt.com/docs/build-skills) |

## Evidence, public boundary, and limitations

Community feedback is an unverified self-report, never part of formal
effectiveness aggregates. If you completed the workflow without a problem,
the problem description is optional. Share only a brief public/synthetic workflow summary. Never share
raw prompts, model responses, logs, attachments, patient data, private schema,
or credentials. The form cannot guarantee that it will block sensitive content.

The Skill ranks governing sources ahead of implementation literature and keeps
confirmed facts, assumptions, limitations, and provenance visible. The
repository's deterministic Evals check response contracts; they do not prove
source accuracy, clinical validity, causal validity, or complete real-world
coverage.

The repository also contains a separate [effectiveness evaluation
framework](evals/effectiveness/README.md) for public offline dry runs and a
separately authorized exploratory human pilot. The framework's presence does
not mean a pilot was conducted and makes no observed-effectiveness claim.

## Optional OMOP metadata connector

The optional OMOP metadata connector is a governed verification aid, not part
of ordinary Skill use. Consider it only when the user explicitly authorizes
read-only metadata access in the current request. The public Skill owns the
pinned OMOP CDM v5.4 catalog and contract, derived from the official v5.4.2
release provenance, its 13-table allowlist, and the public validator/status
logic. The private `tmucrd-adapter` owns authorization, `get_capabilities`,
tbls schema inspection and redaction, raw schema material, credentials, and
connection configuration.

The fixed 13-table allowlist is metadata-only: it permits no row access or SQL
execution. A closed redacted summary can identify logical mapping gaps, but it
cannot establish data fitness, study readiness, governance approval, or an
analysis result. It cannot produce `executable` or `validated` status by
itself. See [the installation guide](docs/installation.md#optional-omop-v54-metadata-connector)
for the optional offline checker and private-owner conformance boundary.

This public Core contains reusable guidance, synthetic examples, tests, and
packaging tools. It contains no private TMUCRD Adapter, codingbook, data
dictionary, physical schema, linkage rule, PII classification, credential, or
login-gated document, and it is not a TMUCRD data dictionary. Institutional
work requires an approved, versioned private Adapter outside this repository
and current metadata checked in the governed environment.

The [glossary](docs/glossary.md) explains CDISC, SDTM, ADaM, RWD, and RWE.
RWD is not automatically RWE. Target trial emulation is considered only for a
causal-comparative question with the required design fields. `build-rwe-sap`
is optional and not bundled; clin-data-nav never installs it automatically.

Without an approved Adapter, current metadata, parameters, and fixtures, an
implementation request remains `SPECIFICATION ONLY — NOT EXECUTABLE` and must
not invent local tables, columns, joins, codes, or production-ready logic.
Incomplete requests receive question clarification and a missing-information
list rather than fabricated certainty. Using the guidance alone does not require Python. The optional v0.14.1
offline helper `scripts/vocabulary_search.py` uses Python 3.11.
See the [synthetic walkthrough](evals/feasibility-consultation/vocabulary-review.md)
and [contributor setup](CONTRIBUTING.md).
