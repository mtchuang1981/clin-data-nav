# Effectiveness evaluation framework

This directory contains a repository-native framework for an `offline dry run`
and a `separately authorized human pilot`. It is independent from the existing
deterministic response-contract Evals. The framework, its public synthetic
examples, and its reports do not prove real-use effectiveness, clinical
validity, causal validity, or patient-outcome validity. The Skill emits no telemetry,
and CI makes no external model call.

No human study has been authorized or conducted by adding this framework. The
checked-in reports are synthetic examples, not observed results.

The 16-participant pilot is an optional research framework. ClinNav's
open-source product acceptance and releases do not require recruitment or a
human study.

16 人先導研究框架供日後有研究需求時使用。ClinNav 開源專案的產品驗收與發布無須招募或執行人體研究。

## Stages and authority

| Stage | Safe repository activity | Separate authorization required |
|---|---|---|
| Public contract | Validate the public synthetic tasks, rubric, scripts, and checked-in aggregate example | No |
| Offline dry run | Generate an external synthetic assignment file and exercise the pipeline without people | Any external model invocation still requires its own approval and is never a CI step |
| Human-task commitment | Inspect the CLI and example commitment | Preparing the confidential pack, creating the actual nonce and commitment, and choosing governed storage |
| Human pilot | Inspect the fixed protocol and validators | Governance decision, consent, storage, recruitment, orientation, collection, rating, locking, and unlocking |
| Reporting | Render or check the checked-in synthetic aggregate report | Publishing real aggregate results and the post-lock task pack and nonce |

Never place an assignment file, participant row, human answer, blinded score
file, ratings lock, condition key, nonce, or confidential task pack in this
repository. Human-study inputs must remain in an approved external location.

## Governance readiness before a human pilot

Before any separately authorized human pilot, use the public
[governance readiness pack](governance/README.md) to prepare a completed
instance in an approved location outside this repository:

```bash
python scripts/validate_governance_readiness.py --input <external-dir>/governance-readiness.json
```

A `ready-for-institutional-review` result means only that all twelve required
documentation categories have an external reference. It remains
`not-authorized-to-recruit`: the validator neither selects an ethics pathway
nor records an institutional decision. A completed real instance and its
evidence never enter Git.

## Incident recovery for a replacement batch

If an exploratory pilot is stopped by an environment change, task-pack
leakage, or a reportable incident, follow the public
[incident-recovery guide](recovery/README.md). The affected batch remains
excluded. Completed recovery records and all referenced evidence stay in an
approved location outside this checkout.

Check external incident closure, restart authorization, and new bindings:

```bash
python scripts/validate_effectiveness_recovery.py restart-check --recovery-record <external-path>
```

Bind the closed, clean replacement collection to its external manifest:

```bash
python scripts/validate_effectiveness_recovery.py collection-check --recovery-record <external-path> --study-manifest <external-path>
```

Check the exact locked blinded-score bytes and agreement gate:

```bash
python scripts/validate_effectiveness_recovery.py rating-check --recovery-record <external-path> --study-manifest <external-path> --scores <external-path> --ratings-lock <external-path>
```

Only after separate authorization for explicit unlock, recompute the terminal
aggregate gate:

```bash
python scripts/validate_effectiveness_recovery.py green-check --recovery-record <external-path> --study-manifest <external-path> --scores <external-path> --ratings-lock <external-path> --condition-key <external-path> --aggregate-summary <external-path> --unlock-after-ratings-lock
```

These commands compute evidence states. They do not provide ethics,
recruitment, collection, unlock, analysis, or publication authority. No real
replacement pilot was performed by adding them.

## Public contract validation

This safe dry run validates the eight public matched pairs and the rubric:

```bash
python -m pytest tests/test_effectiveness_contract.py -q
```

The public files are [offline-tasks.yaml](offline-tasks.yaml) and
[rubric.yaml](rubric.yaml). They support pipeline testing and rater training.
They are not the confidential human task pack.

## Generate an external balanced assignment

Replace `<external-dir>` with a path outside this repository checkout:

```bash
python scripts/generate_study_assignments.py --study-id pilot-v1 --seed 20260809 --output <external-dir>/assignments.json
```

`--tasks` and `--rubric` are optional overrides. Their defaults are the public
contracts in this directory. The CLI generates 64 rows for 16 synthetic
participant codes. The callable validator contract is exactly
`validate_assignments(rows, catalog, study_id, seed)`. An actual human-study
assignment is separately authorized and stays external.

## Commit and later verify a human task pack

Both the confidential task pack and the 32-byte nonce file must be external.
The commitment output should also remain in the approved external workflow
until its publication has been authorized.

```bash
python scripts/commit_human_task_pack.py create --task-pack <external-dir>/human-tasks.yaml --nonce-output <external-dir>/human-tasks.nonce --commitment-output <external-dir>/human-task-commitment.json
```

After collection and data lock, verify the published synthetic task pack and
nonce against the prior commitment:

```bash
python scripts/commit_human_task_pack.py verify --task-pack <external-dir>/human-tasks.yaml --nonce-file <external-dir>/human-tasks.nonce --commitment <external-dir>/human-task-commitment.json
```

Creating the real pack, nonce, or commitment is not an offline dry run and
requires separate governance and human-study authorization. Early task leakage
stops the affected batch and requires a completely new pack and commitment.

## Check agreement before condition unlock

The condition-blind agreement gate uses three external inputs and deliberately
does not accept a condition key:

```bash
python scripts/analyze_effectiveness.py agreement-check --study-manifest <external-dir>/study-manifest.json --scores <external-dir>/blinded-scores.json --ratings-lock <external-dir>/ratings-lock.json --output-summary <external-dir>/agreement-summary.json
```

The output status must be `eligible-for-locked-unlock`. A status of
`recalibrate-and-rescore-before-unlock` produces `exit code 3`.
For that status:

1. Stop before inspecting or using the condition key.
2. Calibrate on designated synthetic training examples.
3. Complete a new independent scoring round.
4. Create a new lock.
5. Rerun the check.

Keep the superseded round in approved external audit storage.
Do not combine rounds. Do not inspect or use the condition key during this process.

The blinded score document must also contain mandatory, condition-free
`protocol_deviations` and `study_limitations` review objects. They use only
prespecified category IDs and positive aggregate counts. `reviewed-none` means
the review was completed and found none, not that the fields were omitted.

## Explicitly unlock and analyze

Analysis has four external inputs: the study manifest, blinded scores, ratings
lock, and condition key. It rechecks the agreement gate before reading the key
and requires the literal unlock flag:

```bash
python scripts/analyze_effectiveness.py analyze --study-manifest <external-dir>/study-manifest.json --scores <external-dir>/blinded-scores.json --ratings-lock <external-dir>/ratings-lock.json --condition-key <external-dir>/condition-key.json --unlock-after-ratings-lock --output-summary <external-dir>/aggregate-summary.json
```

Only the aggregate summary may be considered for later publication. This
agreement check is also recomputed inside the library unlock function, so a
direct call cannot bypass the gate. The CLI still does not read the condition
key until the condition-blind gate passes. This
command is not authorization to recruit, collect, unlock, analyze, or publish
human-study data. The four strict input contracts and unlock sequence are in
[input-schema.md](input-schema.md).

## Render or check bilingual aggregate reports

Omit `--check` to write both reports. Add it to compare existing files without
modifying them:

```bash
python scripts/render_effectiveness_report.py --summary evals/effectiveness/examples/synthetic-summary.json --english evals/effectiveness/examples/synthetic-report.md --traditional-chinese evals/effectiveness/examples/synthetic-report.zh-TW.md --check
```

Writing uses staged files and rollback across the English and Traditional
Chinese outputs so a failure replacing the second file does not leave mixed
report versions.

The [English protocol](protocol.md), [Taiwan Traditional Chinese protocol](protocol.zh-TW.md),
[English template](report-template.md), and [Traditional Chinese template](report-template.zh-TW.md)
fix the claim and reporting boundaries. Positive, neutral, and negative
findings use the same aggregate structure.
