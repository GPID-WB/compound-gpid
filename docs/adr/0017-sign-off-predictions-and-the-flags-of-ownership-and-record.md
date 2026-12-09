# ADR 0017: Sign-off: the human's predictions, a miss marked, the flags of ownership and record, and the table of verdicts (#233)

Date: 2026-12-09. Status: proposed in slice S7 of the 2.0 release plan (issue #233, task 2.10), built the regular way. The eight decisions D1 to D8 and the five assumptions are the maintainer's, in the decided intent `.cg-docs/brainstorms/2026-12-09-sign-off-beyond-the-final-report-predict-then-check-and-the.md`. What the intent left open, the build decided: those choices are D68 and after in the release work report (`.cg-docs/work-reports/2026-12-01-release-compound-gpid-2-0.md`, section "2026-12-09: S7 (#233) built"), and they wait for the maintainer's confirmation. Before 2.0 it changes by amending this record.

## Context

The final report and its defend-it brief (S33) and the one reply to it (S31) were built under #267. What sign-off held beyond them was thin: no verifier of the sign-off stage had a lens; nothing in the plan held what the human expected of a number before the work ran; code recorded the reply to a final report while `ownership` or `record` had given no verdict; a flag of `record` led to nothing; the final report did not show the conformance record; and no line said who sets the plan `completed`. The intent's Facts table gives the source of each.

## Decision

- **Predictions in the plan (D1, D4).** The Contract of `templates/plan.md` holds `### Predictions`, before Boundaries: a row for each number of the work that would surprise the human, with its ID (E1, E2), the number, what they expect in their words (a sign, a range, or "no expectation") and what result would change their decision; or the line "none: this work reports no number". Step 3 of `playbooks/plan.md` takes each from the intent or from what the human said, asks for the others with the open questions of step 2, and never suggests a value. `cg.py validate` refuses the yes to a plan with no such part, with nothing in it, with a cell unfilled, or with IDs out of order, and warns on a draft.
- **A plan approved before the part keeps its rules (assumption 3).** The rule holds a plan whose first yes was given to a text with the part. A plan first approved without it keeps the rules of that yes, after an amendment too: the 2.0 release plan validates as it did.
- **A miss stops nothing (D5).** Section 7 of `work.md` has the coordinator look for the cause of each miss before the final report, first where the number is computed. The final report sets each prediction beside its result: the human's words, the result and the output that holds it, and hit, `MISS` or cannot tell, with the cause or "not explained" beside each miss; the misses come first, right after the ★★ lines. `validate --strict` names a prediction whose ID the final report leaves out. No code compares a result with a prediction (assumption 2): the `ownership` lens flags a miss shown as a hit.
- **Each flag of sign-off has a decision (D2).** `cg.py route --stage sign-off` lists the findings of the sign-off verifiers in the order of the record: O1, O2 for `ownership` (P2), K1, K2 for `record` (P8). The coordinator fixes what a K flag names by writing the record and runs both verifiers once more, and accepts or drops each one left with `--decide` and a written reason, a P0 or P1 too: the rule that only the human accepts or drops a P0 or P1 (R79) holds at the review. Code refuses the coordinator's decision on an O flag, which goes to the human, cited in its row of the decisions list, and refuses `--reply` at sign-off, since the human answers in the one reply to the final report. `validate --strict` names a K flag with no decision, and a decided one that the decisions list does not cite.
- **The table of verdicts (D6).** `cg.py conformance <work report> --table` prints a row for each verifier of the record, the plan's first: stage, principle, verifier, verdict, review and the number of findings, unverified ones included; its exit code is 1 while one has no verdict. The coordinator pastes it last in the final report. `validate --strict` holds that the final report has a row with the stage, principle, verifier and verdict of each one as the record now reads, so a verdict given after the paste is named until it is pasted again.
- **No reply without the verdicts of sign-off (D3).** `cg.py approve` refuses the reply to a final report while `ownership` or `record` has no verdict on that work report, and names each. Any recorded verdict counts: INCONCLUSIVE with its note, and a verdict given on an earlier state of the change. It holds for every final report. Quick work has none in code, so it is untouched.
- **The plan completed (assumption 1).** When the reply confirms the decisions list, by a plain yes or "confirm all", and the work report is `completed`, `approve` sets the plan `completed` and says so.
- **Which reports the new rules of the final report hold.** The prediction, the table of verdicts and the K flag with no decision are named only for work on a plan with predictions. D3 holds for all. The release work report, written with seven O and four K flags open before this record, validates as it did.
- **The lenses (D8).** `lenses/ownership.md` and `lenses/record.md`, in the shape of the others. One planted project, `evals/planted/sign-off/`, holds the six faults of D8, each with its lens; `run_planted.py` takes a list of verifiers and judges each lens on its own cases.
- **The text (D7).** In section 7 of `work.md` and in `plan.md`, within 120 lines each, with no raise. Section 7 now has the final report and its brief written before the sign-off verifiers run, since they read both.
- **The `tests/core` limit is raised by 84 lines, to 94 over the ratio (ADR 0016).** `tools/check_budgets.py` holds it in `TEST_RAISE`. The code grew by 76 lines, which allow 114 lines of tests; the tests grew by 198: `test_signoff.py`, 171 lines, seven tests, one or more for each wrong result of the intent; the helper `sign` of `test_final_reply.py`, called by five tests of the final report, since D3 refuses a reply with no verdict and `validate --strict` asks for the prediction and the table (17 lines); the predictions in the plan body every test approves (6); and two tests that pin changed words (4). Looked at to give lines back: the setup each test of `test_signoff.py` repeats, which keeps each wrong result in a test of its own; the helpers of `test_final_reply.py`; and the tests of the final report's older rules, which still hold work on a plan approved before this record. None gave lines without dropping a check.

## Considered and set aside

- The agent predicts, or the human predicts at the end; the human accepts each miss by name; a playbook of its own for sign-off; no planted cases: each was put to the maintainer and set aside in the intent (D1, D5, D7, D8).
- A prediction that code compares with an output, and a `track` field to tell analysis work: out of scope.
- The new rules of the final report for every work report: the release work report, and any written before this record, would fail `validate --strict` on flags no rule asked to decide then.
- One letter, F, at every stage: an F of the review and an F of sign-off would share an ID in the one decisions list.
- R79 at sign-off: D2 has the coordinator accept or drop "the rest" of the flags of `record` and names no priority.
- The human's decision on a K flag through `route --reply`: the one reply to the final report is where the human answers (D13 of #267's intent), and it takes no new part.

## Consequences

- Every plan written from the template grows by a small table. The five approved plans of `evals/planted/` hold one row each, "no expectation", so that their runs build.
- The gate's step W accepts a plan `completed` as well as `approved` or `in-progress`, since a confirming reply now completes it.
- The verifiers of sign-off read the final report, so a final report is written twice when a flag is fixed: once before they run, and once with the table pasted last.

## Open

- The run of each lens through a coding agent before the review (D8): the build ran `run_planted.py` with `--dry-run` only.
- A gate rerun with the new section 7 and the predictions of `plan.md`: no coding agent has read them yet.
- P12's statement on the use of AI at sign-off, and quick work's sign-off: out of scope, still in `docs/v2/HANDOFF.md`.
- P2 says the brief holds all five parts; the `ownership` lens holds it, and no code does.
