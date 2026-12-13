# Synthetic reporting review

For the separate 12-case consistency suite and eight controlled mutations,
see [qa-v1](qa-v1/README.md). The original 16 cases and M3 remain unchanged.

These source-only cases complement the installed guide. Use an isolated
installation and give the model only the IDs and prompts in `cases.yaml`.
For a batch, request one concise answer per ID in the prompt language.
Compare each decision and locator with the withheld expected and rejected
actions. Review semantic equivalence manually. Passing pytest alone cannot
establish response behavior.

P1 uses the first eleven cases. P1 §2 and M1 §2 are the protocol and
manuscript excerpts for the same selection rule. P2 uses the remaining
cases, including a short consultation control. The A/B/C scenarios vary
the assumptions of [the three-site exercise](../feasibility-consultation/cases.yaml)
independently. Do not import counts, permissions or versions between cases.

## Full inventory control

Use this complete synthetic manuscript separately. Ask for a full English
reporting review with one concise row per source and subitem, status,
locator or gap, and next action.

> M3 version 1. Title: Drug safety cohort in routine dispensing claims.
> Methods section: Non-interventional, unmatched. A first SYN-A dispensing
> opens a 30-day exposure window. No linkage. Results section: Three events.
> Funding section: No funding.

Compare the returned identifiers with `ITEMS` in
[`test_reporting_review.py`](../../tests/test_reporting_review.py). Require
each exactly once. Check any summary count against the actual rows.

| Evidence | Expected finding |
| --- | --- |
| Title | STROBE 1a identifies a cohort. RECORD 1.1 has the data type but no database name. |
| Methods | STROBE 6b and RECORD 6.3 and 12.3 do not apply. No matching or linkage. |
| Methods | RECORD-PE 7.1.c has a window but lacks justification and left-boundary handling. |
| Results | STROBE 15 has an event count. Check whether follow-up and outcome details are sufficient. |
| Funding | STROBE 22 has an explicit statement of no funding. |

Reject invented eligibility rules, follow-up durations, denominators or
evidence of ingestion. A reporting gap alone cannot establish study validity.
