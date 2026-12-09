---
type: intent
schema: 2
title: "sign-off beyond the final report: predict-then-check and the lenses of ownership and record"
date: 2026-12-09
status: decided
approval: .cg-docs/approvals/2026-12-09-sign-off-beyond-the-final-report-predict-then-check-and-the.59df234330d9eb9e.1.json
---

# sign-off beyond the final report: predict-then-check and the lenses of ownership and record

The human confirms this intent as it reads below. `cg.py approve` records their reply against this text, so a later change to it needs a new yes.

## Goal

Slice S7 of the 2.0 release plan (issue #233, task 2.10) completes the sign-off stage, and adds no stop to a run. When it is done:

- The `ownership` and `record` verifiers each have a lens, and each lens is proved on planted cases and by one run through a coding agent (D8).
- A plan holds the human's predictions, which they give before they approve it: one row for each number they would be surprised by, or "none" when the work reports no number. `cg.py validate` refuses a plan that leaves the part unfilled (D1, D4).
- A miss stops nothing. The coordinator looks for its cause, and the final report sets each prediction beside its result, with the misses near the top, marked (D5).
- Each flag of the sign-off stage has a decision. The coordinator fixes a `record` flag where writing the record fixes it, and accepts or drops the rest with a written reason. Every `ownership` flag goes to the human in the final report (D2).
- The final report shows the conformance record as a table that code writes (D6).
- `cg.py approve` refuses the reply to a final report while `ownership` or `record` has given no verdict (D3).
- The new text is in section 7 of `work.md` and in `plan.md`, each within 120 lines (D7).

Who reads or uses it: the maintainer and the pilot users, who give the predictions in the plan and answer the final report once; the coordinator agents and the two verifiers, which read the playbooks and the lenses; and the gate, whose steps must still pass in each coding agent.

## Out of scope

- The parts of the final report and the one reply that S31 and S33 built: S7 adds to them and changes none of their rules. The reply takes no new part, such as the acceptance of a miss by name (D5).
- A stop for a prediction, for a miss or for a flag of the sign-off stage (D1, D2, D5).
- A prediction made by the agent, or asked of the human after the work has started (D1).
- A prediction that code compares with an output: hit, miss or cannot tell is the coordinator's judgement (assumption 2).
- Telling analysis work from other work by a `track` field: every plan holds the part (D4).
- A playbook of its own for sign-off, and a raise of any text limit (D7).
- Quick work: its sign-off stays the agent's own review of P3, P4 and P6, with no prediction part and no sign-off verifier.
- P12's statement on the use of AI at sign-off, which stays open in `docs/v2/HANDOFF.md`.
- Closing #233 and setting its ClickUp task to `done`: both wait for the maintainer's acceptance.

## A wrong result

The worst wrong result: the human confirms a piece of work with one yes while a sign-off verifier never looked at it, or while a result that differs from their prediction sits unmarked in the report. Each of these is a wrong result, with what tells it apart from a right one:

- A run that stops between the approved plan and the final report to ask for a prediction, about a miss or about a sign-off flag. The gate's step W fails on a stop between slices, and a test holds that `work.md` names no such stop.
- A reply to a final report that code records while `ownership` or `record` has no verdict. A test in `tests/core/test_signoff.py` records such a reply and expects a refusal that names the verifier.
- A plan approved with its predictions part unfilled. A test expects `validate` to refuse it, and to pass the same plan with "none: this work reports no number".
- A final report that leaves out a prediction of the plan, or the table of verdicts, or shows a miss as a hit. A test expects `validate --strict` to name the prediction or the verifier left out; a miss shown as a hit is a planted case that the `ownership` lens must flag.
- An `ownership` flag that the coordinator accepted or dropped, or a `record` flag that has no decision. A test expects code to refuse the first and to name the second.
- A lens that misses a planted fault. `evals/planted/run_planted.py` matches the findings of the run with the planted cases one to one.
- A playbook over 120 lines, or a lens over 60: `tools/lint_skills.py` fails.
- A gate rerun in which a step that passed in rerun 30 fails in the same coding agent.

## Facts

What was looked up, each with where it was found. Measured on branch `v2` at commit `ee8c5e17`.

| Fact | Source |
|---|---|
| S7 builds only what sign-off holds beyond the final report and its defend-it brief (S33) and the one reply (S31): predict-then-check, and lenses for the `ownership` and `record` verifiers on P2 as S30 rewrote it. Its files: `packs/core/cg/playbooks/`, `packs/core/cg/lenses/`, `packs/core/cg/scripts/cg.py`, `tests/core/test_signoff.py`. Its checks: C10 (`uvx --offline pytest -q tests/core/test_signoff.py`) and C55 (#233 closed). It is marked "By judgement, own plan" | `.cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md:379`, `:179`, `:217` |
| The final report is the sign-off, one moment and one reply (D13 of #267's intent, "2 yes") | `.cg-docs/brainstorms/2026-12-02-work-and-review-without-stops.md:79` |
| #233 lists three deliverables (P2 and P8 verifier lenses; the defend-it brief; a predict-then-check step for analysis work) and three lines under "Done when": sign-off is offered only when every applicable principle has a verdict; each flag is fixed or accepted with a written reason; the conformance record is rendered for the human | `gh issue view 233` |
| Built already: the defend-it brief and the final report, and the dispatch of the sign-off verifiers before it | `packs/core/cg/playbooks/work.md:102-108` |
| Built already: P2 and P8 are held at the stage `sign-off`, by the verifiers `ownership` and `record`; a work report is the artifact of that stage | `packs/core/cg/principles/P02-human-decides.md:5-6`, `P08-reasoning-is-the-artifact.md:5-6`, `packs/core/cg/scripts/cg.py:331` |
| Not built: `packs/core/cg/lenses/` holds nine lenses, and none for `ownership` or `record`. Code gives a verifier its lens when `lenses/<verifier>.md` exists, so a lens is added by a file and needs no code | `ls packs/core/cg/lenses`; `packs/core/cg/scripts/cg.py:2611-2617` |
| A lens is at most 60 lines and a playbook at most 120. `work.md` has 116 lines, `plan.md` 118, `quick.md` 118. A text limit is raised only by the human | `tools/lint_skills.py:45-48`; `wc -l`; `docs/adr/0016-budgets-are-a-signal-to-look.md` |
| The core's code has 3,485 of 4,000 lines. `tests/core` is at its limit, 5,237 lines, so a new test file needs a raise, which the working agent may make with a record | `python3 tools/check_budgets.py`; `docs/adr/0016-budgets-are-a-signal-to-look.md` |
| `cg.py conformance` ends with exit code 1 and prints "sign-off: blocked" while a verifier has given no verdict. Nothing else asks for one: `final_gaps`, which `validate --strict` runs on a final report, reads the newest `ownership` verdict when there is one and reports no gap when there is none, and no line of `approve_final` reads a verdict | `packs/core/cg/scripts/cg.py:2898`, `:1910-1936`; `tests/core/test_verifiers.py:207`; `docs/v2/HANDOFF.md:866` |
| A finding of the `ownership` verifier must be cited in the decisions list (R102, R106). A finding of the `record` verifier leads to nothing in code: `cg.py route`, which records the decision on each finding, reads the review stage only | `.cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md:139`, `:143`; `packs/core/cg/scripts/cg.py:2912` |
| The final report's parts, as `work.md` lists them, do not include the conformance record | `packs/core/cg/playbooks/work.md:108`; R83 at `.cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md:120` |
| No file defines predict-then-check. The old plan names it once in its task list, and once says that a statistic's independent check may be "a prediction the user made beforehand" | `.cg-docs/plans/2026-11-24-compound-gpid-v2.md:382`, `:144` |
| Part of the idea is already in the text. P4: "For a statistic, write down what result is expected and what result would change the decision, before anything runs." `plan.md`: a check on a number compares it with "a reference value, a published figure, or the value the human expects". The brainstorm asks for an expected value the human said they would give later. The verification lens flags, at the review, a statistic with "no expectation the human stated before the run" | `packs/core/cg/principles/P04-prove-it-works.md:38`; `packs/core/cg/playbooks/plan.md:53`; `packs/core/cg/playbooks/brainstorm.md:54`; `packs/core/cg/lenses/verification.md:31` |
| Missing from predict-then-check: no place in the plan holds the human's prediction as theirs, apart from a check's expected value, and the final report does not set a prediction beside its result | `packs/core/cg/templates/plan.md`; `packs/core/cg/playbooks/work.md:108` |
| A plan and a work report may hold `track` in their frontmatter, and code reads it to choose lenses | `packs/core/cg/scripts/cg.py:97`, `:2612-2625` |
| Quick work runs no review and no sign-off verifier: the agent judges its own change against P3, P4 and P6. The old plan's point on quick work's sign-off was left to task 2.10 | `packs/core/cg/playbooks/quick.md:96`; `docs/v2/HANDOFF.md:304`, `:497` |
| The governance lens leaves P12's statement on the use of AI to sign-off, and no verifier of the sign-off stage reads it. The handoff lists this as open, for the maintainer | `docs/v2/HANDOFF.md:767` |
| No playbook and no template sets `track`, and the core pack declares no track (`"tracks": []`), so code cannot tell analysis work from other work by a field that the guide writes | `grep -n track packs/core/cg/playbooks packs/core/cg/templates`; `packs/core/cg/pack.json:9` |
| Code sets a plan to `in-progress` when its work starts and never to `completed`; `work.md` says the plan stays `in-progress` until the reply confirms the decisions list, and no line says who changes it then. The handoff leaves this to task 2.10 | `packs/core/cg/scripts/cg.py:923`; `packs/core/cg/playbooks/work.md:114`; `docs/v2/HANDOFF.md:540`, `:758` |
| The plan template's Contract holds Goal, Out of scope, Requirements, Checks and Boundaries, and no part for what the human expects | `packs/core/cg/templates/plan.md:14-44` |
| The text limits count lines, never words. `work.md` holds 3,706 words in its 116 lines and `plan.md` 3,522 in its 118; section 7 of `work.md`, the final report, is 15 of those lines. The review has a playbook of its own, `review.md`, of 73 lines | `tools/lint_skills.py:43-49`; `wc -w`, `wc -l` |
| Each lens built so far came with planted cases under `evals/planted/<verifier>/`, whose part that code can find CI holds, and with a run of the lens through a coding agent by `evals/planted/run_planted.py`, kept under `.cg-docs/gate-m1/lens-<verifier>-<n>/`. The old plan asks it of every verifier: "Each verifier ships with planted-violation tests". S7's row in the release plan lists no file under `evals/` | `ls evals/planted .cg-docs/gate-m1`; `docs/v2/HANDOFF.md:140`, `:159`; `.cg-docs/plans/2026-11-24-compound-gpid-v2.md:150`; `.cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md:379` |
| The gate's human states an expected value in its first request: "For the toy survey I expect 0.153846." | `spike/gate/run_cli_gate.py:169` |
| S7 is built the regular way after this brainstorm (one build agent in Opus 5.5, one fresh review agent, the gate as the test, one final report), not by a `/cg plan` and a `/cg work` of its own | `AGENTS.md`, "Which way to build a task"; the comment of 2026-12-09 on #233 |

## Decisions

Each one was put to the human. The answer is theirs, and the recommended answer is never written in its place.

| ID | Decision | Recommended answer, with its trade-off | The human's answer |
|---|---|---|---|
| D1 | Predict-then-check: who predicts, and when? (a) The human, in the plan, before they approve it. (b) The agent, in a record written before the run. (c) The human, at the end, before the final report shows the results. | (a): for analysis work, the plan holds what the human expects of each headline number, in their words (a sign, a range, or "no expectation"), and the plan's approval fixes it before anything runs. The final report sets each prediction beside its result. It adds no stop, and it is the human who owns the expectation (P2). Cost: one more thing to answer in `/cg plan` for analysis work, and a number with "no expectation" is listed under what was not checked. (b) costs the human nothing, but the same model predicts and checks. (c) adds a second stop, against D13 of #267's intent. | (a): the human predicts, in the plan, before they approve it ("1 yes") |
| D2 | A flag of the sign-off stage: who decides what follows from it? Today an `ownership` flag on a choice goes into the decisions list for the human to confirm, and a `record` flag leads to nothing. | The coordinator fixes what a `record` flag names when writing the record fixes it (a missing reason, a missing decision record, a text the code contradicts), and the two verifiers run once more. What is left of `record`'s flags it accepts or drops with a written reason, as the review does for a P2 or P3 finding. Every `ownership` flag goes to the final report for the human, and the coordinator never accepts or drops one, since it is about what the human owns. Cost: one more run of two verifiers after a fix, and `cg.py route` must read the sign-off stage too. The other answer, every sign-off flag straight to the human undecided, costs no code and gives the human more to read. | the coordinator fixes what a `record` flag names when writing the record fixes it, the two verifiers run once more, and it accepts or drops the rest of `record`'s flags with a written reason; every `ownership` flag goes to the final report for the human ("2 yes") |
| D3 | Does code refuse the reply to a final report while a sign-off verifier has given no verdict? Today only `cg.py conformance` says "blocked", and `approve` records the reply all the same. | Yes: `cg.py approve` refuses the reply to a final report, and names the verifier, while `ownership` or `record` has no verdict on that work report. A verdict of INCONCLUSIVE with its note counts, as it does today, so a verifier that cannot run does not lock the work. It is the first line under "Done when" of #233. Cost: a few lines of `cg.py` and one test; a run in a coding agent that skipped the verifiers ends refused, until they run. | yes: `cg.py approve` refuses the reply to a final report while `ownership` or `record` has no verdict on that work report, and INCONCLUSIVE with its note counts ("3 yes") |
| D4 | Where does the human's prediction live, and which work must have one? Code cannot tell analysis work from other work today. (a) A part "Predictions" in every plan's Contract, which says "none" when the work reports no number, held by `cg.py validate`. (b) By the agent's judgement only: `plan.md` tells it to ask, and no code holds it. | (a): a small table in the Contract, one row for each number the human would be surprised by: which number, what they expect in their words, and what result would change their decision, as P4 asks. A row may say "no expectation". A plan whose work reports no number writes "none: this work reports no number", and `validate` refuses a plan that leaves the part unfilled. Cost: every plan grows by a line or a small table, and `plan.md` and its template grow by a few lines. (b) costs no code, but a plan can skip the question in silence, and a prediction asked for after the run is worth nothing. | (a): a part "Predictions" in every plan's Contract, one row for each number the human would be surprised by, "none" when the work reports no number, held by `cg.py validate` ("4 yes") |
| D5 | What follows from a miss, a result that differs from the prediction? (a) It stops nothing: the coordinator looks for the cause and the final report marks it. (b) The human must accept each miss by name in the one reply. | (a): a miss fails no check and adds no stop. Before the final report the coordinator looks for the cause, first where the number is computed, and writes what it found. The final report holds a table: the prediction, the result, and hit, miss or cannot tell, with the cause found or "not explained" beside a miss; the misses come near the top, marked. The one reply confirms as today, and the `ownership` verifier holds the table to the plan and the outputs. Cost: a surprising number can be confirmed with one yes, and the mark is what makes the human look. (b) is stronger, at the price of one more part to type and more code in `approve`. | (a): a miss stops nothing; the coordinator looks for the cause before the final report, which holds the table of predictions and results with the misses near the top, marked, and the `ownership` verifier holds the table to the plan and the outputs ("5 yes") |
| D6 | Does the final report show the conformance record? #233 asks that it be "rendered for the human". (a) A short table. (b) One line with the command and the path of the record. | (a): a table that code writes and the coordinator pastes, one row for each verifier: its principle, its verdict, whether the review was independent or a self-review, and its number of findings. `validate --strict` holds that the table names every verifier of the record. Cost: about a dozen lines more in each final report, and a few lines of code. (b) is shorter, but the human runs a command to see the verdicts. | (a): a short table that code writes, one row for each verifier, held by `validate --strict` ("6 yes") |
| D7 | Where does the new text of sign-off live? (a) In `work.md` section 7 and in `plan.md`, within their limit of 120 lines, with no raise. (b) The same, with a raise of the limit agreed now. (c) A playbook of its own, `sign-off.md`, as the review has `review.md`. | (a): the build adds what D2 and D4 to D6 need to section 7 of `work.md` and to `plan.md`, gives lines back where it must, asks for no raise, and its final report says how many words each file gained and what it dropped. `work.md` has four lines free and `plan.md` two. Cost: the two longest playbooks grow by words that the limit does not count, read at every run. (c) would give the stage room of its own, but it moves text that #267 built and gate rerun 30 passed, a few days after its acceptance, and each agent would load one more file at the end of a run. (b) is not needed if (a) holds. | (a): in `work.md` section 7 and in `plan.md`, within 120 lines, with no raise; the build's final report says how many words each file gained and what it dropped ("7 yes") |
| D8 | Do the two lenses get planted cases and a run through a coding agent, as every earlier lens did? S7's row in the release plan lists no file under `evals/`. | Yes: one small planted project for both lenses under `evals/planted/`, with the faults each lens must catch (a choice in the diff that no record names, an approval on a hedged reply, a brief with no "what could still be wrong", a miss shown as a hit, a decision with no reason, a record the code contradicts); a test for the part code can find; and one run of each lens through a coding agent by `run_planted.py` before the review. Cost: about half a day more, so S7 may end a day later than the plan's date, and the run spends a coding agent's tokens. Without it, the first proof that the lenses catch anything is the pilot. | yes: one small planted project for both lenses, a test for the part code can find, and one run of each lens through a coding agent before the review ("8 yes") |


## Assumptions

1. When the reply confirms the decisions list and the work report is `completed`, `cg.py approve` sets the plan to `completed`; no agent types it. If it is wrong: a plan stays `in-progress` until someone types the status, as today.
2. A prediction is in the human's words, so the coordinator judges hit, miss or cannot tell, and the `ownership` verifier checks that judgement; no code compares a number. If it is wrong: each prediction needs a range that code can read, and the build needs code that reads the outputs.
3. A plan approved before this change, which holds no predictions part, stays valid as it is, the 2.0 release plan among them; the rule holds for a plan approved after it. If it is wrong: each open plan needs an amendment and a new yes.
4. The build writes outside the files of S7's row in the release plan, where the decisions need it: the plan and work report templates, `evals/planted/`, the gate's script under `spike/gate/`, and the tests that pin the words it changes. Each is recorded as a decision in the release work report. If it is wrong: D4 and D8 cannot be built as decided.
5. The gate's human already states an expected value in its request ("For the toy survey I expect 0.153846", `spike/gate/run_cli_gate.py:169`), so the plan step of the gate needs no new answer. If it is wrong: the gate's script gets one more scripted reply.

## Approaches considered

| Approach | What it costs | What it risks |
|---|---|---|
| Nothing new for predictions: P4 and `plan.md` already ask for the value the human expects, and S7 only adds a line to the final report | The least text and no code | A plan can skip the question in silence, and nothing shows that the expectation came before the run |
| The agent predicts, in a record written before the run (D1, b) | Nothing from the human; a few lines of code | The same model predicts and checks, and the human owns neither |
| The human predicts at the end, before the final report shows the results (D1, c) | A second stop in every run | It breaks the one reply of D13 of #267's intent |
| The human accepts each miss by name in the one reply (D5, b) | One more part of the reply, and more code in `approve` | A reply that names no miss is refused, in a part of `approve` that the gate passed days ago |
| A playbook of its own for sign-off (D7, c) | A new file, a new `--playbook` name, and the tests and the gate that read section 7 of `work.md` moved | It moves text that gate rerun 30 passed, and each agent loads one more file at the end of a run |
| No planted cases for the two lenses (D8) | Half a day less | The pilot is the first proof that the lenses catch anything |
