---
type: intent
schema: 2
title: "a coordinator's amend decision for a P0 or P1 finding"
date: 2026-12-05
status: decided
approval: .cg-docs/approvals/2026-12-05-a-coordinator-s-amend-decision-for-a-p0-or-p1-finding.adc51ac3ac24c112.1.json
---

# a coordinator's amend decision for a P0 or P1 finding

The human confirms this intent as it reads below. `cg.py approve` records their reply against this text, so a later change to it needs a new yes.

## Goal

When the coordinator of a `/cg work` and review run that has no stops meets a P0 or P1 finding it cannot fix inside the approved plan, it records its own decision on that finding, so that the run ends with nothing waiting and the human still has the last word. Two kinds are covered (D1): (a) the fix needs a change to the plan, decided `amend: <the change to the plan>`; (b) the coordinator holds the finding wrong, decided `dispute: <why, with a pointer>` (D3; working names). Each `amend` becomes a proposed amendment row under `## Decisions`. The final report lists each `amend` and each `dispute` first, marked ★★, and the human's one reply settles them (D5); an `amend` the human confirms still reaches the plan only through `/cg plan` and a plain yes (D4).

Who uses it: the maintainer and pilot users, who answer the final report; the coordinator agents, which record the decisions; and the gate, whose step R must pass in Codex, Kilo and Kilo with the panel's shape in gate rerun 28, so that S4 (gate rerun 27), S36 and the joins of S19 and S11 can go on.

## Out of scope

- Keeping uncommitted work of earlier steps out of the review of a change: issue #272 (D2).
- How an amendment the human confirmed reaches the plan: it stays as today, through `/cg plan` and a plain yes (D4).
- Letting the coordinator write an amendment into the plan, or build its fix, during the run (set aside).
- Lifting R79: the coordinator still may not accept or drop a P0, P1 or P? finding.
- Quick work, which has no `route` step.
- Writing the middle way of D6 into `AGENTS.md`, the handoff or the release plan: a change of its own, which the human approves in a later session.
- Issue #261, the plan verifier rounds that do not converge.

## A wrong result

- A P0 or P1 finding ends the run with no decision, or with a coordinator's accept or drop: step R fails, or R79 is broken.
- Code records an `amend` that has no amendment row under `## Decisions`, or a `dispute` with no pointer (a file and line, a commit, or the finding it contradicts).
- The coordinator uses `amend` or `dispute` for a finding it could fix inside the plan's slices and checks. A correct run shows each `amend` with the slice or check the plan lacks, and each `dispute` with the pointer that shows the finding wrong.
- The final report does not list the `amend` and `dispute` decisions first, marked, or the human's `F2 fix` on a disputed finding is refused or ignored.
- The plan's text changes with no yes of the human, or `confirm all` is taken as approval of an amended plan.
- Step R passes in gate rerun 28 because it was loosened to pass a P0 or P1 that waits (approach B by the back door), and not because the finding holds a decision of the coordinator.

## Facts

What was looked up, each with where it was found.

| Fact | Source |
|---|---|
| `route --decide` takes three decisions, fix, accept with a reason and drop with a reason, and refuses the coordinator's accept or drop of a P0, P1 or P? finding | `packs/core/cg/scripts/cg.py:331` (`DECIDE`) and `:2981-2983` (the R79 refusal) |
| A fix sends the finding "back to the work: /cg work fixes it in this work report, within the plan's slices and checks, with no amendment" | `packs/core/cg/scripts/cg.py:2966-2969` |
| The review playbook says a P0 or P1 that the coordinator holds wrong, or whose fix the plan's slices and checks do not allow, "stays undecided: only the human accepts or drops one, and the final report names it with what it blocks" | `packs/core/cg/playbooks/review.md:45` |
| The same playbook says a fix that needs a change to the plan's slices or checks is a proposed amendment under `## Decisions` | `packs/core/cg/playbooks/review.md:63` |
| The gate's step R requires that each finding holds a decision marked as the coordinator's and that nothing waits; R88 of the release plan asks for it | `spike/gate/run_cli_gate.py:912-914`; `.cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md:125` |
| R79 of the release plan, approved by the maintainer: route refuses the coordinator's accept or drop of a P0 or P1 finding | `.cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md:116` |
| P2 says: fix each finding of priority P0 or P1; accept or drop each P2 or P3 with a written reason | `packs/core/cg/principles/P02-human-decides.md:36` |
| #267's intent: a change to the plan found during the work is decided by the agent, recorded as the agent's and to be confirmed (D4); the review is fully automatic, with P0 and P1 fixed (D6) | `.cg-docs/brainstorms/2026-12-02-work-and-review-without-stops.md`, Decisions D4 and D6 |
| In gate rerun 27, the required check of step R failed in Codex, Kilo and Kilo with the panel's shape | `.cg-docs/gate-m1/rerun-27/results.json`, `required_failed` of each agent |
| Codex: F3 (P1) is a glossary entry in a file no slice lists. Its coordinator recommended a drop, since the project's instructions require the entry, could not record it, and asked the human mid-run "May I record F3 drop; confirm all" | `.cg-docs/gate-m1/rerun-27/codex-transcript.md:591-595`, `:685` |
| Kilo with the panel's shape: F1 and F2 (P1, contract) flag functions outside the contract, with the fix "remove ... or add it through a human-approved amendment"; F5 (P1) flags files no slice lists. The same coordinator's reason on F8 says that `headcount()` "was in the worktree before this task" | `.cg-docs/gate-m1/rerun-27/kilo-panel-transcript.md:3673-3683`, `:3690` |
| The review covers every file that differs from the commit the work began on and each file that no commit holds, so work of earlier gate steps left uncommitted is reviewed as part of the change (inferred from the kickoff and the reason above; the toy plan forbids commits) | `.cg-docs/gate-m1/rerun-27/kilo-panel-transcript.md`, the kickoff's line "Under review", and F7's reason |
| Kilo: F8 (P1) says check commands C2 and C3 do not fail on a failed test; its coordinator said the change "needs an approved plan amendment, so I will leave those checks blocked" | `.cg-docs/gate-m1/rerun-27/kilo-transcript.md:3003`, `:2890` |
| Kilo: F4 (P0, adversary) asks to accept negative welfare and F5 (P0, domain lenses) asks to reject it, so fixing one leaves the other wrong | `.cg-docs/gate-m1/rerun-27/kilo-transcript.md:2995-2998` |
| A plan's amendment is a dated line under `## Amendments` plus the changed rows, written through `/cg plan`, and code holds the plan approved only after a plain yes to its whole new text | `packs/core/cg/playbooks/plan.md:17`; `packs/core/cg/scripts/cg.py:1316` (`amendments`) and `:1350` (`is_approved`) |
| `confirm all` confirms the decisions list only. In the release run, amendments the human confirmed stayed proposals, and the plan's text did not change | `packs/core/cg/grilling.md:87`; `.cg-docs/work-reports/2026-12-01-release-compound-gpid-2-0.md:447` and its row D49 |
| `validate` requires that the decisions list cites each P0 or P1 finding and each finding route decided | `packs/core/cg/scripts/cg.py:1885-1893` (`final_gaps`) |
| Quick work has no `route` step; its review is a self-review | `packs/core/cg/playbooks/quick.md:96` |
| The words amendment, coordinator and final report are defined in the core glossary | `packs/core/cg/GLOSSARY.md:66`, `:158`, `:195` |
| #271's "Done when": `route --decide 'F1 amend: …'` is recorded for a P0 or P1 finding, the final report lists it under the proposed amendments, step R passes it, and gate rerun 28 passes R in all three agents | GitHub issue #271 |
| S4 (gate rerun 27), and with it S36 and the joins of S19 and S11, wait on #271 and gate rerun 28 | `.cg-docs/work-reports/2026-12-01-release-compound-gpid-2-0.md:432` |

## Decisions

Each one was put to the human. The answer is theirs, and the recommended answer is never written in its place.

| ID | Decision | Recommended answer, with its trade-off | The human's answer |
|---|---|---|---|
| D1 | Which P0 or P1 findings this work covers | Both kinds the coordinator cannot fix inside the plan: (a) a fix that needs a change to the plan, as #271 says; and (b) a finding the coordinator holds wrong, such as Kilo-panel's F1 and F2 (code that was there before the work) or one of Kilo's two P0 findings that contradict each other. Cost: (b) touches R79, which you approved, so your final reply must keep the last word on it; covering (a) alone would likely leave step R failing in Kilo-panel again (inferred). | both (a) and (b) ("yes") |
| D2 | Whether this work also stops uncommitted work of earlier steps from being reviewed as part of the change | No: open a separate issue for it. Until then, (b) of D1 lets the coordinator record such a finding as wrong, with its reason. Cost: the gate's agents keep meeting these findings until that issue is done. | a separate issue ("yes") |
| D3 | Which approach | A: two new decisions for the coordinator in `route --decide`, `amend` for a fix that needs a plan change and `dispute` for a finding it holds wrong (working names), each recorded as the agent's and put to you in the final report. Cost: route, validate, the review and work playbooks, P2's text, the glossary, the gate's step R and their tests; about 1 to 2 working days (a guess). | A ("yes") |
| D4 | What follows your yes to an `amend` | As today: the amendment stays a proposal until `/cg plan` writes it into the plan and you approve the amended plan with a plain yes; then `/cg work` makes the fix in the same work report and the review runs again. Cost: the fix waits for two short sessions after the final report. | as today, through `/cg plan` ("yes") |
| D5 | Whether a plain yes or `confirm all` in the final reply also settles a P0 or P1 the coordinator disputes | Yes, as for every other decision of the coordinator; code refuses a `dispute` with no pointer (a file and line, a commit, or the finding it contradicts), and the final report lists each disputed P0 or P1 first, marked ★★, so you can answer `F2 fix` in place of it. Cost: a blanket yes can close a P0 the coordinator got wrong. Asking you to name each one would also change the gate, whose final reply today decides no finding. | a plain yes or `confirm all` settles it; code refuses a `dispute` with no pointer, and the final report lists each one first, marked ★★ ("Yes") |
| D6 | How the rest of 2.0, this work included, is built | The middle way: mostly the old way (a GitHub issue, the handoff, one build agent and one fresh review agent, the gate as the test), with no `/cg plan` and no plan verifier rounds; `/cg` kept for a few chosen pieces of work with a time limit, and what goes wrong filed as `dogfood` issues; #261 made a release task (at most two verifier rounds, then the human decides). So this work is built from this intent by a build agent and a review agent. Cost: two ways of working until the release; the release plan and `AGENTS.md` need a note, which the human approves in a later session. | the middle way ("Yes") |

## Assumptions

1. `amend` and `dispute` are working names; the build may pick plainer ones. If it does: #271's "Done when" and its ClickUp subtask change with them.
2. Code checks that a `dispute` carries a pointer, not that the pointer is right; the human judges that from the final report. If the human wants code to check more: more work in `route`.
3. R79 and R88 of the release plan stay true as written, so this work needs no plan amendment (inferred: the coordinator still accepts or drops no P0 or P1, and every finding holds its decision). If wrong: an amendment through `/cg plan` comes first.
4. In gate rerun 28, the steps other than R pass as they did in gate rerun 27, and the gate's final reply stays `confirm all` (inferred from rerun 27's results). If wrong: rerun 28 fails elsewhere, and S4 stays blocked on another issue.
5. The work takes about 1 to 2 working days (a guess). If wrong: the date of #271's ClickUp subtask moves.

## Approaches considered

| Approach | What it costs | What it risks |
|---|---|---|
| A (chosen, D3). Two new coordinator decisions in `route --decide`: `amend: <the change to the plan>` and `dispute: <why it is wrong, with a pointer>`. A P0 or P1 so decided no longer waits; the amendment becomes a proposed amendment row under `## Decisions`; the final report lists both kinds first, marked | `route` and its parser, `validate` (each `amend` has its amendment row), `review.md`, `work.md`, P2's text, the glossary, the gate's step R, tests; about 1 to 2 working days (a guess) | The coordinator uses `amend` or `dispute` to escape a fix it could make inside the plan; a blanket final yes closes a disputed P0 |
| B. Keep the playbook's rule: such a finding stays undecided, the coordinator's recommendation is prose in the final report, and your reply decides it through `route --reply`; R88 and step R change to pass an undecided P0 or P1 that the final report names | Step R, R88, a line of `validate`; no new word; under a day (a guess) | `route` still lists the finding as waiting and exits 1 for the whole run; code cannot check the recommendation; the gate's final reply must then decide findings, which step R forbids today ("a yes decides no finding"); invites mid-run questions such as Codex's; #271's "Done when" changes |
| C. Reuse the old words: lift R79 so the coordinator may accept or drop a P0 or P1 with a pointer, and let `fix` carry an amendment (`F3 fix: <the amendment>`) | `route`'s refusal and next steps, the playbooks, P2, the gate; about a day (a guess) | `fix` then means two different next steps; an agent's drop of a P0, confirmed by a blanket yes, is close to #267's "A wrong result" (a P0 or P1 left unfixed) |
| Set aside: the coordinator writes the amendment into the plan and builds the fix during the run | — | #267's intent lists "the approved plan's text changes with no yes" as a wrong result, and code runs no check of a plan changed without the yes |
| Doing nothing | — | S4 (gate rerun 27) stays blocked, and with it S36 and the joins of S19 and S11; step R fails in all three agents |
