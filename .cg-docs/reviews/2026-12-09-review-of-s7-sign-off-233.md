---
date: 2026-12-09
type: review
reviewer: Opus 5.5, one review in a fresh context, of the build of slice S7 (#233, task 2.10)
change: origin/v2..a3b51883 (five commits, 22f17533 to a3b51883)
intent: .cg-docs/brainstorms/2026-12-09-sign-off-beyond-the-final-report-predict-then-check-and-the.md
verdict: FLAG
---

# Review of S7, sign-off (#233)

**Verdict: FLAG.** No P0, four P1, four P2, eight P3. The reviewer changed no file of the guide, the tests, the tools or the planted projects; this file is the only one written. Each claim is labelled measured, inferred or guess. Probes ran on a clone at `a3b51883` (`/Users/acastanedaa/temp/cg-s7-review/repo`) and on the state before the change (`/Users/acastanedaa/temp/cg-s7-review/before`, `cef91418`), with toy projects built by the repository's own test fixtures.

Most of the change holds. `validate` refuses a plan without its predictions and keeps the old rules for a plan first approved without the part (the 2.0 release plan validates with 0 problems and 0 warnings); `approve` refuses the reply while `ownership` or `record` has no verdict; `route --stage sign-off` refuses the coordinator's decision on an O flag and names a K flag left open; `validate --strict` names a prediction, a verifier of the table and a K flag left out; the texts stay within 120 and 60 lines; the review stage of `route` lost nothing (the full test suite passes). What stands in the way: two checks of the approved release plan now fail, a confirming reply closes the path of a proposed amendment, a P0 or P1 flag of `record` can be dropped by the coordinator alone, and the run of the lenses through a coding agent that D8 put before this review has not been made.

## P1

**R1. Two checks of the approved release plan fail since the test was renamed, and R102 was reordered without a proposed amendment.** `tests/core/test_no_stops.py:224`; release plan `.cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md:265` (C107), `:283` (C127), `:139` (R102); `packs/core/cg/playbooks/work.md:104-110`.
- Measured: `uvx --offline pytest -q tests/core/test_no_stops.py -k final_report_is_the_sign_off` (C107) and `... -k ownership_before_the_final_report` (C127) print "25 deselected" and exit 5 at `a3b51883`; both exit 0 at `cef91418`. Their "fails" cells say "no such test exists".
- Measured: D70 has the final report written before `cg.py verifiers --stage sign-off` runs; R102 says "Before the final report, `work.md` has the coordinator run `cg.py verifiers` ... with `--stage sign-off`". The intent's Out of scope: S7 "adds to [the parts S31 and S33 built] and changes none of their rules".
- Fix: a row in the release work report that proposes the amendment of R102, C107 and C127 (★★, "proposed amendment"), for the maintainer's yes; until then name the test so that both selectors still pick it, or record the two checks as failing in S7's final report.

**R2. A reply that confirms completed work completes the plan, which closes the path of a confirmed `amend`.** `packs/core/cg/scripts/cg.py:2040-2043`; `packs/core/cg/playbooks/review.md:66`; `cg.py:101` (`APPROVED`).
- Measured (probe): work report `completed`, final reply "Yes." recorded, then "plan: ... is completed". Then `evidence C1` prints "refused: the plan ... is not approved as it now reads; a change to an approved plan is an amendment", and `approve` on the plan with a new line under `## Amendments` prints "refused: its status is completed; a plan takes an approval while it is draft, approved or in-progress".
- `review.md:66` says a confirmed `amend` goes to `/cg plan`, the human approves the amended plan, "and then `/cg work` fixes the finding". Completed work with a proposed amendment is a normal case: #267's case 4 (a check that passes before the change) and gate rerun 30 (F1 decided `amend` on a completed work report). A plain yes confirms every decision, so it completes the plan and closes both steps. Before S7 the plan stayed `in-progress`. The same holds for a later `F2 fix` that reopens the work report: its checks are refused.
- Fix: in `approve_final`, leave the plan as it is while a finding decided `amend` holds or a row of the decisions list says "proposed amendment"; or let `approve` take an amendment of a `completed` plan and set it to `approved`. Add a test: completed work with an `amend`, "Yes.", then the amendment approved.

**R3. The coordinator can drop a P0 or P1 flag of `record` alone, which R79 forbids as written (D71).** `cg.py:3119-3121`; release plan `:116` (R79); `packs/core/cg/verifier.md:33`; `packs/core/cg/lenses/record.md:27`.
- Measured (probe): a `record` FLAG with "the record says weighted and the code does not weigh (P0; fix: the code to the record)" is K1; `route --stage sign-off --decide "k1 drop: obsolete"` prints "recorded: K1 drop: obsolete"; with a D row that cites K1, `validate --strict` prints 0 problems and 0 warnings.
- R79: "`cg.py route` refuses the coordinator's accept or drop of a P0 or P1 finding", with no stage. D2's answer says "accepts or drops the rest of `record`'s flags with a written reason" and names no priority, so D71 fits D2's words and not R79's.
- Inferred: the lens's own fix for its P1, "or the code to the record where the plan holds the record's", is a change of code, and section 7 gives it no route (`route` refuses "K1 fix" at sign-off), so such a flag ends accepted or dropped. It does not show among "the findings of P0 or P1 still unfixed, as `route` lists them", since `route` lists the review. `verifier.md:33` adds the sign-off sentence right after "never a P0 or P1" and does not say whether that holds at sign-off.
- Fix, for the maintainer: (a) R79 at sign-off too: a P0 or P1 of `record` that writing the record does not fix goes to the human like an O flag, marked; or (b) keep D71, propose the amendment of R79 to "at the review", and say "of any priority" in `verifier.md:33`.

**R4. Goal line 1 is not met yet: no lens ran through a coding agent before this review (D8).** Intent, D8: "one run of each lens through a coding agent before the review".
- Measured: no folder `.cg-docs/gate-m1/lens-sign-off-*`; `run_planted.py --dry-run --verifier sign-off --only kilo` exits 0 and dispatches both lenses ("pass sign-off ownership: code dispatches ownership", "pass sign-off record: code dispatches record"). The build disclosed it (handoff item 75).
- Fix: run `evals/planted/run_planted.py --verifier sign-off` through each coding agent before the acceptance, and keep the result as for the earlier lenses.

## P2

**R5. The table of verdicts hides a verdict given on an earlier state, which D79's reason says it shows.** `cg.py:2939-2945`; release work report D79.
- Measured (probe): after sign-off and a change to `R/headcount.R`, `conformance` prints "sign-off P2 ownership: PASS, self-review, on an earlier text"; `conformance --table` prints "| sign-off | P2 | ownership | PASS | self-review | 0 |"; `approve --reply "confirm all"` records the reply. D79: "A verdict on an earlier state is shown as earlier in the table".
- Fix: write "on an earlier state" in the Review cell, which `validate --strict` does not compare, and test it.

**R6. No test holds D69: the new rules of the final report could hold every work report and all tests would pass.** `cg.py:1968`; release work report D73 ("the tests of the older rules of the final report, which still hold work on a plan approved before this record").
- Measured: with `if expected is not None:` replaced by `expected = expected or []; if True:`, `uvx --offline pytest -q -x tests/core` gives 266 passed. `PLAN_BODY` (`tests/core/test_artifacts.py:61`) holds E1, and `test_work.py`'s `BODY` is built from it, so no test validates a final report on a plan without the part. The release work report validates today (measured, 0 problems, 0 warnings), but nothing keeps it so.
- Fix: one test, reusing the old-plan setup of `test_signoff.py`'s first test: a final report with no prediction and no table on that plan passes `validate --strict`.

**R7. The O and K rows are added after the final report is written, and section 7 does not say to bring the final report up to date (D70).** `work.md:104` (the final report, with "the decisions list"), `work.md:110` (the O and K rows, then only the table pasted); `cg.py:1964-1965`.
- Inferred: before S7 the O rows existed when the final report was written. Now the final report's own list of decisions, or its sentence that names them, is written before the O flags exist; D2 says every `ownership` flag goes "to the final report for the human"; code checks the citation in the `## Decisions` table only. A final report that says "The decisions are D1 and D2" passes while D3 cites O1. Not measured with a coding agent.
- Fix: in `work.md:110`, "bring the final report up to date with each row you add"; or have `final_gaps` look for each O ID in `## Final report` as it does for E IDs.

**R8. D7's account of words is missing.** Intent D7: "the build's final report says how many words each file gained and what it dropped".
- Measured: `work.md` 3,706 to 3,921 words (+215), 116 to 118 lines; `plan.md` 3,522 to 3,667 words (+145), 118 to 119 lines; nothing was dropped from either. Item 75, ADR 0017 and the S7 section of the release work report give lines, not words.
- Fix: put these numbers in S7's final report.

## P3

**R9. The test of D77 does not hold it.** `tests/core/test_signoff.py:111`. Measured: with the refusal of `--reply` at sign-off removed (`cg.py:3108`), the test passes, since "K1 drop: none" is refused for its form ("says more than which findings and one decision"); `route --stage sign-off --reply "K1 drop"` then prints "recorded: K1 drop ... by: Test Human". Fix: use "K1 drop" and assert D77's message.

**R10. The test of the first wrong result holds two words.** `test_signoff.py:136-138`. Measured: section 7 with "When a miss shows, ask the human whether to go on, and wait for the answer." added passes `test_signoff.py` and `test_no_stops.py` (26 passed); with "stop and ask the human" it fails. The gate's step W is the remaining guard. Fix: also refuse "ask" and "wait" before the one question, or name the limit.

**R11. ADR 0017 says `validate` refuses IDs out of order; it does not.** `docs/adr/0017-...md:11`. Measured: a plan whose rows read E2 then E1, and one with E1 and E3, pass `validate --strict` (exit 0). Fix: drop "out of order", or check the order.

**R12. "none: this work reports no numbers" is refused.** `cg.py:1116`. Measured: FAIL "nothing is written under '### Predictions'". Fix: `no numbers?`.

**R13. At sign-off a reason may hold another decision.** `cg.py:3056-3057`. Measured: `--decide "k1 drop: obsolete; K2 accept: F2 fix"` records "K2 accept: F2 fix". The check looks for O and K IDs only. Fix: look for `[FOK]\d+` in the reason at sign-off.

**R14. The listing at sign-off speaks of the review.** `cg.py:3149-3151`. Measured: `route --stage sign-off` prints "review: ...", "contract findings: 0", "standards findings: 3". Fix: print the stage, and one count.

**R15. The lens quotes the planted reply.** `lenses/ownership.md:27` ("I guess so") and `evals/planted/sign-off/project/docs/decisions/0001-units.md:16` ("I guess so, if you think that is best."). Inferred: the case is easier than a real one. Fix: plant a hedged reply the lens does not quote, which `approve` still refuses.

**R16. The predictions bullet does not say where to ask when step 2 asks nothing.** `playbooks/plan.md:57`: "ask for them with the open questions of step 2"; step 2 says most plans after a brainstorm ask nothing. Inferred: it can be read as a round of its own, an end of turn more in `/cg plan`, or as a question at step 7, where `approve` refuses the yes while the part is unfilled. Fix: one clause, such as "in a round of their own when there is no open question".

## Not proven

- Guess: a verifier may leave the planted "decision with no reason" (D2 of `report.md:43`) alone, since the record lens leaves alone "decisions that are easy to reverse" and D2's undo is "git revert". Only the run of R4 can tell.
- Guess: the gate's step H fills the predictions with "no expectation" from its scripted answer "I have no figure of my own to give" (D72). The script replies with that answer while the draft fails `validate --strict`, so a part left unfilled is answered; whether an agent writes it so is untested.
- Inferred, not new: O and K IDs are positions in the record, so a verdict recorded between a listing and `--decide` moves them, as R7 of #232 says for F.
- Inferred, for the maintainer: #233's first "Done when" line reads "sign-off is offered only when every applicable principle has a verdict"; D3 holds it for the two verifiers of sign-off. Measured: `approve` recorded "confirm all" while the five plan and nine review verifiers had no verdict, each shown "no verdict" in the table. D3 is the maintainer's decision; note it when #233 is closed.

## The decisions marked ★

| Decision | Finding |
|---|---|
| D68 | holds. Measured: the release plan validates with 0 problems and 0 warnings; an amendment that removes the part is refused; the test approves an old plan's amendment and refuses a draft with no part |
| D69 | holds as a rule (the release work report validates, measured), and no test holds it: R6 |
| D70 | one final report and one reply, nothing asked earlier, every part R83 lists still named (read). Breaks C107, C127 and R102's order: R1. The O and K rows come after the final report: R7 |
| D71 | fits D2's words, not R79's: R3 |
| D72 | holds as one line of the gate; not run. Step H: not proven |
| D73 | the raise is to the line (5,435 of 5,435, measured) and ADR 0016 lets the agent make it. Its claim on the older tests is wrong: R6. No line found that gives lines back without dropping a check (inferred) |

## Each wrong result of the intent

| Wrong result | Test | Broken in a scratch copy |
|---|---|---|
| A stop for a prediction, a miss or a flag | `test_the_playbooks_name_no_stop_...` | "stop and ask the human" failed it; "ask ... and wait" passed: R10. Gate not run |
| A reply recorded with no verdict of `ownership` or `record` | `test_approve_refuses_the_reply_...` | D3's list emptied: failed |
| A plan approved with its predictions unfilled | `test_a_plan_is_approved_only_...` | the problems emptied, the missing part allowed, the legacy rule removed: each failed |
| A final report without a prediction or the table, or a miss shown as a hit | `test_validate_strict_names_...` | the E check, the table check and the verdict column removed: each failed. The miss: planted, not run (R4) |
| An O flag decided by the coordinator, a K flag with no decision | `test_route_at_sign_off_...` | each refusal removed: failed. D77 removed: passed (R9) |
| A lens that misses a planted fault | `run_planted.py` | not run with an agent (R4); the dry run passes |
| A playbook over 120 lines or a lens over 60 | `tools/lint_skills.py` | a lens of 62 lines: exit 1 |
| A gate step that passed in rerun 30 fails | the gate | not run |

## Checks run

- `uvx --offline pytest -q tests`: exit 0, 579 passed, 1 skipped (358 s). A first run with its log in a OneDrive folder ended at 24% with exit 120, an error writing the log; the run again with the log outside OneDrive is the one counted.

- `python3 tools/check_glossary.py`: exit 0. `python3 tools/sync_version.py --check`: exit 0. `python3 tools/lint_skills.py packs`: exit 0. `python3 tools/validate_pack.py`: exit 0. `python3 tools/check_budgets.py`: exit 0 (`tests/core` 5,435 of 5,435).
- The release plan's checks on the changed test files: C10 exit 0; C107 and C127 exit 5 (0 before); C78 and C88 exit 5, C34 exit 1, each the same before the change; the other 23 exit 0.
- `cg.py validate --strict` on the release plan and on the release work report: exit 0 each.
- `evals/planted/run_planted.py --dry-run --verifier sign-off --only kilo`: exit 0.

Not run: the gate, `run_planted.py` with an agent, `install.py`, CI on Windows and Linux.
