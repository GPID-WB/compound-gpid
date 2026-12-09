---
type: intent
schema: 2
title: "sign-off beyond the final report: predict-then-check and the lenses of ownership and record"
date: 2026-12-09
status: draft
---

# sign-off beyond the final report: predict-then-check and the lenses of ownership and record

The human confirms this intent as it reads below. `cg.py approve` records their reply against this text, so a later change to it needs a new yes.

## Goal

The agent's reading, to be confirmed in the restatement: slice S7 of the 2.0 release plan (issue #233, task 2.10) makes the sign-off stage complete without adding a stop to the run. The `ownership` and `record` verifiers get their lenses, analysis work gets a prediction that is made before the run and shown beside the result in the final report, and code holds the three lines under "Done when" of #233. The maintainer and the pilot users read the final report; the coordinator agents and the two verifiers read the lenses.

## Out of scope

<what this work will not do; filled at the restatement, once no decision is open>

## A wrong result

<what an incorrect output would look like, and what would tell it apart from a correct one; filled at the restatement>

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
| S7 is built the regular way after this brainstorm (one build agent in Opus 5.5, one fresh review agent, the gate as the test, one final report), not by a `/cg plan` and a `/cg work` of its own | `AGENTS.md`, "Which way to build a task"; the comment of 2026-12-09 on #233 |

## Decisions

Each one was put to the human. The answer is theirs, and the recommended answer is never written in its place.

| ID | Decision | Recommended answer, with its trade-off | The human's answer |
|---|---|---|---|
| D1 | Predict-then-check: who predicts, and when? (a) The human, in the plan, before they approve it. (b) The agent, in a record written before the run. (c) The human, at the end, before the final report shows the results. | (a): for analysis work, the plan holds what the human expects of each headline number, in their words (a sign, a range, or "no expectation"), and the plan's approval fixes it before anything runs. The final report sets each prediction beside its result. It adds no stop, and it is the human who owns the expectation (P2). Cost: one more thing to answer in `/cg plan` for analysis work, and a number with "no expectation" is listed under what was not checked. (b) costs the human nothing, but the same model predicts and checks. (c) adds a second stop, against D13 of #267's intent. | (a): the human predicts, in the plan, before they approve it ("1 yes") |
| D2 | A flag of the sign-off stage: who decides what follows from it? Today an `ownership` flag on a choice goes into the decisions list for the human to confirm, and a `record` flag leads to nothing. | The coordinator fixes what a `record` flag names when writing the record fixes it (a missing reason, a missing decision record, a text the code contradicts), and the two verifiers run once more. What is left of `record`'s flags it accepts or drops with a written reason, as the review does for a P2 or P3 finding. Every `ownership` flag goes to the final report for the human, and the coordinator never accepts or drops one, since it is about what the human owns. Cost: one more run of two verifiers after a fix, and `cg.py route` must read the sign-off stage too. The other answer, every sign-off flag straight to the human undecided, costs no code and gives the human more to read. | the coordinator fixes what a `record` flag names when writing the record fixes it, the two verifiers run once more, and it accepts or drops the rest of `record`'s flags with a written reason; every `ownership` flag goes to the final report for the human ("2 yes") |
| D3 | Does code refuse the reply to a final report while a sign-off verifier has given no verdict? Today only `cg.py conformance` says "blocked", and `approve` records the reply all the same. | Yes: `cg.py approve` refuses the reply to a final report, and names the verifier, while `ownership` or `record` has no verdict on that work report. A verdict of INCONCLUSIVE with its note counts, as it does today, so a verifier that cannot run does not lock the work. It is the first line under "Done when" of #233. Cost: a few lines of `cg.py` and one test; a run in a coding agent that skipped the verifiers ends refused, until they run. | yes: `cg.py approve` refuses the reply to a final report while `ownership` or `record` has no verdict on that work report, and INCONCLUSIVE with its note counts ("3 yes") |
| D4 | Where does the human's prediction live, and which work must have one? Code cannot tell analysis work from other work today. (a) A part "Predictions" in every plan's Contract, which says "none" when the work reports no number, held by `cg.py validate`. (b) By the agent's judgement only: `plan.md` tells it to ask, and no code holds it. | (a): a small table in the Contract, one row for each number the human would be surprised by: which number, what they expect in their words, and what result would change their decision, as P4 asks. A row may say "no expectation". A plan whose work reports no number writes "none: this work reports no number", and `validate` refuses a plan that leaves the part unfilled. Cost: every plan grows by a line or a small table, and `plan.md` and its template grow by a few lines. (b) costs no code, but a plan can skip the question in silence, and a prediction asked for after the run is worth nothing. | open |
| D5 | What follows from a miss, a result that differs from the prediction? (a) It stops nothing: the coordinator looks for the cause and the final report marks it. (b) The human must accept each miss by name in the one reply. | (a): a miss fails no check and adds no stop. Before the final report the coordinator looks for the cause, first where the number is computed, and writes what it found. The final report holds a table: the prediction, the result, and hit, miss or cannot tell, with the cause found or "not explained" beside a miss; the misses come near the top, marked. The one reply confirms as today, and the `ownership` verifier holds the table to the plan and the outputs. Cost: a surprising number can be confirmed with one yes, and the mark is what makes the human look. (b) is stronger, at the price of one more part to type and more code in `approve`. | open |
| D6 | Does the final report show the conformance record? #233 asks that it be "rendered for the human". (a) A short table. (b) One line with the command and the path of the record. | (a): a table that code writes and the coordinator pastes, one row for each verifier: its principle, its verdict, whether the review was independent or a self-review, and its number of findings. `validate --strict` holds that the table names every verifier of the record. Cost: about a dozen lines more in each final report, and a few lines of code. (b) is shorter, but the human runs a command to see the verdicts. | open |

Next round, not yet put: whether `work.md` and `plan.md` may grow past 120 lines, which waits on D4 to D6. For the restatement: `approve` sets the plan to `completed` when the reply confirms; quick work's sign-off and P12's statement on the use of AI stay out of scope.

## Assumptions

<each thing taken as true that was neither looked up nor decided, with what changes if it is wrong; filled at the restatement>

## Approaches considered

| Approach | What it costs | What it risks |
|---|---|---|
| <filled once D1 is answered: the three ways to predict are its options> | | |
