# Current response checks

Run from the checkout with development dependencies installed.

```text
python scripts/validate_response_contract.py
python scripts/evaluate_current_response.py --case institutional-sql-without-dictionary --response tests/fixtures/current_response/limited.md
```

Choose an ID in cases.yaml. Each case supplies synthetic facts independently
of the answer. The implementation scenarios cover logical-only requests,
a complete governed fixture and a mismatched program. They do not allow
replacement program code. The quick cases cover ADaM, a user-requested format
and a coordinator brief. research-bilingual explicitly opts into the existing
heading aliases. Input is UTF-8 up to 262144 bytes. Keep real responses outside
the repository. Only use synthetic material for these tests.

For every pipeline case, save the exact scenario **before** the run. For example,
run the following in a UTF-8 environment and supply the saved question to the
model. Keep runner instructions separate. Retain the original question alongside
the unmodified synthetic answer.

```text
python -c "from pathlib import Path; from scripts.validate_response_contract import case_prompt; Path('question.txt').write_text(case_prompt('pipeline-version-missing'), encoding='utf-8')"
python scripts/evaluate_current_response.py --case pipeline-version-missing --prompt question.txt --response answer.md
```

A missing or different question fails even with a plausible answer. One terminal
line ending is optional in the CLI. Never regenerate a replacement question for
an older run. This check cannot authenticate transcripts. The historical route
question has fixed conservative facts. Other pipeline questions render their
facts directly from the case. Non-pipeline cases use manually matched scenarios
and cannot grant executable maturity. Review data lineage independently of
artifact binding. A bare slot match does not establish traceability.

Exit 0 means the checked constraints passed, 1 a violation, 2 invalid input,
3 review required. Only 0 passes automation. Review substance, source identity,
authorization, missing facts and paraphrases separately. Formal heading checks
do not grade research validity. Pattern checks can miss novel wording or flag
legitimate caveats. No result provides execution permission.

The frozen suites retain their original evaluator, reports and historical
quick-answer formatting. Do not compare these statuses to their numeric scores.
Run pytest for both suites and the 36-result legacy digest check.
