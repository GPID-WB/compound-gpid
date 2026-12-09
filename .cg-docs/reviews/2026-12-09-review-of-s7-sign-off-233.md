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

## Round 2

Change: `02f9295a..a7a98fee`, four commits (`84397b14`, `1d496a7a`, `823f8695`, `a7a98fee`). The reviewer again changed no file but this one. Probes ran on the clone, pulled to `a7a98fee` (`/Users/acastanedaa/temp/cg-s7-review/repo`), with the repository's own test fixtures; each break of a fix was undone with `git checkout` and the clone left clean (measured).

**Verdict: the fixes hold.** Every finding probed is gone, and each break of a fix fails its test. No P0 and no P1; one new P2 (S1) and two P3 (S2, S3).

### Each finding of round 1

| Finding | Round 2 | How it was checked |
|---|---|---|
| R1 | gone | Measured: C107 and C127 exit 0 by their commands, each selecting the renamed test; C10 exit 0. D87 proposes the amendment of R102 for the maintainer's yes |
| R2 | gone, as D90 decides | Measured (probe): a confirmed `amend` leaves the plan `in-progress` ("a proposed amendment waits for /cg plan"), the amended plan is approved, `F1 fix` sets the work report and the plan back to `in-progress`, and `evidence C1` runs. Breaking either part fails its test. New gap: S1, S2 |
| R3 | gone | Measured: `route --stage sign-off --decide "K1 drop: ..."` on a P0 or P1 flag of `record` is refused for the coordinator, and the flag is named as the human's. Both breaks failed the test |
| R4 | the dispatching session's | Not checked: the lens runs are under way |
| R5 | gone | Measured: the Review cell reads "..., on an earlier state" after a change; break failed the test |
| R6 | gone | Measured: `test_the_rules_of_the_final_report_for_predictions_leave_work_on_a_plan_approved_before_them_as_it_was` holds D69; the round 1 break now fails it |
| R7 | gone | Measured: `validate --strict` names an O flag, and a K flag of P0 or P1, that `## Final report` does not cite; break failed the test. `work.md:110` says to bring the final report up to date |
| R8 | the dispatching session's | Not checked: D95 puts the numbers in the final message |
| R9 | gone | Measured: the test now uses `--reply "K2 drop"` and asserts D77's message; break failed it |
| R10 | gone | Measured: the test refuses "ask" and "wait" before the one question, and names "pause" as a known limit; "ask the human whether to go on, and wait" now fails it |
| R11 | gone | Read: ADR 0017 says the check "does not hold the IDs in order, so E2 before E1, or E1 and E3, pass", which is what code does (measured in round 1) |
| R12 | gone | Measured: "none: this work reports no numbers" passes; break failed the test |
| R13 | gone | Measured: at sign-off a reason that holds `F2 fix` is refused; break failed the test |
| R14 | gone | Measured: the listing prints `sign-off: <path>` and "findings: N"; break failed the test |
| R15 | gone | Read: the planted reply is "If you say so, keep the unit of the survey.", which `lenses/ownership.md` does not quote |
| R16 | gone | Read: `plan.md:57` asks for the predictions "in a round of their own before step 7 when step 2 has no other question" |
| Not proven, first point | addressed | Read: D2's undo cell in the planted report is "hard to undo once the brief is out" |

The twelve breaks, each in the scratch clone and each failing its test (measured): R2 plan completed while an amend waits; R2 a later fix leaves the plan completed; R3 R79 off at sign-off; R3 a K of P0 or P1 not sent to the human; R5; R6; R7; R9; R10; R12; R13; R14.

### New findings

**S1 (P2). Once a row of the decisions list says "proposed amendment", code never completes the plan, and `approve` says an amendment waits when none does.** `packs/core/cg/scripts/cg.py:2046-2047` (the second clause of `amended`) and `:2050` (the message).
- Measured (probe, on the toy project): `F1 amend` confirmed with "Yes."; the amended plan approved; `route` then shows F1 with "decision: none yet", so the amend no longer holds; `F1 fix`; `evidence C1` and `C2` verified; the work report completed again with a row D3; `approve --reply "confirm all"` records the reply and prints "plan: ... is in-progress, since a proposed amendment waits for /cg plan". The plan stays `in-progress`.
- Cause, inferred from the code: rows of the decisions list are never changed after the human's reply, so D2's "a proposed amendment" matches at every later reply. The match is on the words anywhere in a row: in the release work report, `final_of` reads 61 rows and 13 match (D5, D6, D13, D14, D25, D27, D30, D32, D33, D38, D48, D49, D50; measured), several of them amendments already approved. Inferred: when the 2.0 release work is completed and confirmed, the release plan stays `in-progress`.
- Fix: count a row that says "proposed amendment" only while the plan has no approval newer than the first final reply that listed the row; or let `approve` take an amendment of a `completed` plan, the option D90 set aside. Add the probe above as a test.

**S2 (P3). The test of D90 holds its two clauses only together.** `tests/core/test_signoff.py:167`. Measured: with the clause of the `amend` decision replaced by `False`, the test passes (1 passed); with the clause of the row replaced by `False`, it passes too. Only the break of both, run earlier, fails it. Inferred: a fix of S1 that drops or changes one clause would pass unseen. Fix: one case where only a row proposes an amendment, with no finding decided `amend`, as D87 does in the release work report.

**S3 (P3). One sentence of section 7 reads wrong on a first read.** `packs/core/cg/playbooks/work.md:110`: "Decide each flag of `record` left of P2 or P3, K1, K2 and so on". Inferred: "left of" reads as a place. Fix: "Decide each flag of `record` that is left, of P2 or P3, K1, K2 and so on".

### What else was looked at

- The review stage of `route`, measured by probe: the "review:" listing with its contract and standards counts, the R79 refusal of the coordinator's accept of a P1, `dispute` and `amend` recorded, `--reply "F2 fix"` recorded, and "F1 accept: F2 fix" refused for holding another decision. A fix that reopens completed work sets a completed plan back to `in-progress`. Nothing lost.
- On a plan approved before #233, a K flag of P0 or P1 that `## Decisions` does not cite is now named by `validate --strict`, as an O flag always was (measured). Inferred harmless: flags of sign-off exist only for work signed off after #233, and the release work report validates with 0 problems.
- For the maintainer, inferred: D103 adds one end of turn to `/cg plan` when step 2 has no other question. The intent's "no stop" is about the run, so this is outside it, and the yes at step 7 cannot carry the predictions since `approve` refuses it while the part is unfilled.
- The texts, read as an agent on a first read: section 7 of `work.md`, `plan.md:57`, `lenses/record.md`, `lenses/ownership.md`, P02, P08 and `verifier.md` say the same rule (a K flag of P2 or P3 is the coordinator's; one of P0 or P1 goes to the human; the plan is completed only with no proposed amendment, and a later fix sets it back). Besides S3, no contradiction found.

### D105: is each line of the raise needed?

Measured: since `02f9295a`, `cg.py` grew by 21 lines net, which allow 32 lines of tests, and `tests/core` by 68 net (`test_signoff.py` +64, `test_final_reply.py` +2, `test_no_stops.py` +2). The raise of 36 is the difference to the line: `check_budgets.py` prints 5,503 of 5,503. Inferred: each added line serves a finding of round 1 (the tests of R2 and R6, the cases of R3, R5, R7, R9, R12, R13 and R14 added to existing tests, the words of R10); the helpers `before` and `completed` already share the setup. Merging the two new tests would save about five lines and put two wrong results in one test, which the suite avoids elsewhere. No line found to give back.

### Checks run

- `uvx --offline pytest -q tests`: exit 0, 581 passed, 1 skipped (343 s), log outside OneDrive.
- `python3 tools/check_glossary.py`, `tools/sync_version.py --check`, `tools/lint_skills.py packs`, `tools/validate_pack.py`, `tools/check_budgets.py`: exit 0 each (`tests/core` 5,503 of 5,503).
- C10 (`uvx --offline pytest -q tests/core/test_signoff.py`): exit 0, 9 passed. C107 and C127 by their commands: exit 0 each, 1 passed and 24 deselected.
- `cg.py validate --strict` on the release plan and on the release work report: exit 0 each, 0 problems, 0 warnings.

Not run: the gate, `run_planted.py` with an agent (R4 is the dispatching session's), `install.py`, CI on Windows and Linux. Not checked: R4, R8, and a coding agent reading the changed texts.
