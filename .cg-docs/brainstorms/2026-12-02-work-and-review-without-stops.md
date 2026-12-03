---
type: intent
schema: 2
title: "work and review without stops"
date: 2026-12-02
status: decided
approval: .cg-docs/approvals/2026-12-02-work-and-review-without-stops.1b1d0451ccc6c905.1.json
---

# work and review without stops

The human confirms this intent as it reads below. `cg.py approve` records their reply against this text, so a later change to it needs a new yes.

## Goal

The human decides before the work and confirms after it. In `/cg brainstorm` and `/cg plan` the human takes every important decision. Then one `/cg work` runs the whole approved plan alone: a coordinator agent dispatches as many agents as the work needs to build the slices, to compare options and pick the best one, and to check what was built; it then reviews, verifies and validates the result; and it ends with one report that says what was done against the plan and which decisions it took, and why, for the human to confirm or change. In between, it asks the human only before an action that cannot be undone. In the human's words: "let the agent work by itself as much as possible, yet having taken all the important decisions before that."

Who uses it: the maintainer, who builds the rest of 2.0 this way, and every user of Compound GPID 2.0, since the change rewrites principle P2. Issue #267 tracks it.

## Out of scope

- Brainstorm and plan keep their questions and their yes: that is where the decisions are taken.
- The data rule (P12): a dataset the data register does not clear stays closed, and reading it stays a stop.
- What counts as a yes to an action that cannot be undone: still a plain yes, recorded by code.
- A separate autopilot command (v1 #59), and a setting that brings the old stops back for one project.
- The coding agent's own permission settings, such as Claude Code's auto mode: the guide neither sets them nor counts them as the human's yes.
- Decisions the approved plan leaves to the maintainer by name, such as the acceptances of S5 and the name of S6 in the 2.0 release plan: they stay the maintainer's.

## A wrong result

- A run stops between the approved plan and the final report for an action that can be undone, or to ask which option to take; or the human has to start a slice by hand.
- Worse: a run does an action that cannot be undone without the human's plain yes on record first: a merge into `main`, a tag, a publication, an email, deleting data that no commit holds, reading a dataset that is not cleared. What tells it apart: before each such action, the work report holds a `tier` record with `irreversible=yes` and an `approve` record of a plain yes.
- The final report leaves out a decision the agent took: a choice of method, default, threshold, data source or scope in the diff that no line of the decisions list and no line of the plan names (P2's ownership verifier finds it).
- The approved plan's text changes with no yes, or a P0 or P1 finding of the review stays unfixed and unreported.

## Facts

What was looked up, each with where it was found.

| Fact | Source |
|---|---|
| With an approved plan, `cg.py tier` stops in code only for an `irreversible` reason and for a data file the plan's data register does not list | `packs/core/cg/scripts/cg.py:163` (`ALWAYS_STOP`) and `:1633` |
| While the newest `tier` record holds a stop with no yes, `evidence` records no check | `packs/core/cg/scripts/cg.py:1773-1783` (`open_stop`) |
| `work.md` counts a push into a shared branch and a comment to anyone as actions that cannot be undone, and stops for each one even when the plan names it | `packs/core/cg/playbooks/work.md:75` |
| `work.md` also stops for a check that fails after two attempts, a change to the plan, the plan's Ask first list and a `guard` finding | `packs/core/cg/playbooks/work.md:80-83` |
| Code runs no check of a plan that was changed without the human's yes | `packs/core/cg/playbooks/work.md:81` |
| Quick work stops at `tier: elevated` for a yes to its contract, and puts a `choice` reason to the human | `packs/core/cg/playbooks/quick.md:47` |
| In review, the human decides fix, accept or drop for each finding, as a hard stop, and code records only that reply | `packs/core/cg/playbooks/review.md:38-46` |
| Every worker agent reads "Decisions are the human's" and is told never to push, comment or send a message | `packs/core/cg/worker.md:11-12` |
| P2 today reads "Finding facts is the agent's job. Making decisions is the human's."; its checks include a stop each time for what cannot be undone and a `decided-by` that names a person on each decision record | `packs/core/cg/principles/P02-human-decides.md:13` and its section "Deterministic checks" |
| The 2.0 release plan builds each slice through its own `/cg` run, and its Ask first list names a push to `origin/v2`, a change to a check, the order of the slices and the use of Fable 5.2 | `.cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md:26`, `:213`, `:231` |
| On 2026-12-01, S1 stopped three times (actions A, B and C) for actions the approved plan named, each of which could be undone | `.cg-docs/work-reports/2026-12-01-release-compound-gpid-2-0.md:105` |
| Sign-off (2.10, #233, "hard stop 2") is not built yet; it is slice S7, right after S6, estimated 2026-12-03 to 2026-12-04 | GitHub issue #233 (open); the release plan's tables of slices and of Estimated dates |
| The guide already starts each verifier as an agent in a fresh context, and runs them itself one by one, as a self-review, where the coding agent cannot start another agent | `packs/core/cg/SKILL.md:81` |
| The v1 coordinator intent of 2026-11-12 left automation out "only when a demonstrated need and separate authorization exist" | `.cg-docs/brainstorms/2026-11-12-cg-agent-coordinator.md:145-146` |
| The gate script mentions a stop 34 times, and 13 files under `evals/`, `spike/` and `tests/` mention a hard stop or an irreversible action | `grep -c` on `spike/gate/run_cli_gate.py` and `grep -rli` under `evals`, `spike`, `tests`, run on 2026-12-02 |
| A temporary rule applies the decisions below in this repository until #267 is built | `AGENTS.md`, section "Work and review without stops", commit `5f129f3e` |
| The maintainer saves Fable 5.2 for tasks that truly need it, since the account hit its usage limit | `docs/v2/HANDOFF.md:113` and its section "Which model builds which task" (`:717`) |
| What the human wants the coordinator to do: "dispatch as many agents as needed to do the all the work, assess options, select the best one, and continue. When work is preliminary done, the "coordinator" agent should collect all the results put the together and assess the quality, review, verify and validate if needed." | the human, 2026-12-02 |

## Decisions

Each one was put to the human. The answer is theirs, and the recommended answer is never written in its place.

| ID | Decision | Recommended answer, with its trade-off | The human's answer |
|---|---|---|---|
| D1 | Where the rule lives | Rewrite P2 as "The human decides before and confirms after. In between, the agent works alone and asks only before what cannot be undone." No new principle. Cost: P2's verifier, its checks and every text that cites P2 change; a new principle beside it would leave two rules that disagree. | rewrite P2 ("all as recommended") |
| D2 | What counts as an action that cannot be undone, the only reason to stop mid-way | A merge into `main`; a tag or a release; publishing a package, a dataset, a report, a site or an announcement; an email or a message to people; deleting data that no commit or copy holds; rewriting shared git history; changing access or credentials; a repository transfer or rename; reading a dataset the data register does not clear. No stop, each recorded with how to undo it: commits and pushes to the working branch, issues, labels, ClickUp tasks and dates, files in the project. Cost: a hole in this list lets an agent act without asking. | that list ("all as recommended") |
| D3 | When the actions that cannot be undone are asked for | All in one question in the final report. An earlier stop only when later work depends on one, and only after everything that does not depend on it is done. Cost: an action waits for the end even when the human would have said yes at once. | one question at the end ("all as recommended") |
| D4 | A change to the plan found during the work | The agent decides within the plan's goal and limits, writes it down as decided by the agent and to be confirmed, and goes on. When the goal cannot be reached, it does all it can and reports what blocked it. Cost: work built on a change the human then rejects is undone. | the agent decides and records it ("all as recommended") |
| D5 | A check that will not pass | Option agents try other approaches; when it still fails, the slice is marked blocked, the other slices go on, and the report says so. Cost: more model use on a hard check; a blocked slice is seen only at the end. | try other approaches, then mark it blocked ("all as recommended") |
| D6 | Review | Fully automatic: P0 and P1 findings fixed; P2 and P3 accepted or dropped with a written reason; each one in the decisions list. Cost: the human sees the findings only in the report, and an accept they would refuse waits for the end. | fully automatic ("all as recommended") |
| D7 | How the plan stage leaves fewer decisions to the work | Each plan holds the rules for choosing between options (such as correctness before speed), the choices it expects to come up and the list of actions that cannot be undone; plans stop saying "each slice in its own `/cg` run". Cost: planning takes longer. | stronger plans ("all as recommended") |
| D8 | Approval wording | A plain yes only for the actions that cannot be undone; the final confirmation takes "confirm all" or numbered changes. Cost: `cg.py` needs a record for that confirmation. | plain yes only for what cannot be undone ("all as recommended") |
| D9 | When it starts | Today, a temporary rule in `AGENTS.md` makes this repository work this way before the guide is rewritten. Cost: two texts disagree until #267 is built; the rule says that `AGENTS.md` wins in this repository. | today ("all as recommended") |
| D10 | Where it goes in 2.0 | New slices in the 2.0 release plan after S6 and before the pilot (S17), so that the pilot tests the new way. Cost: the later dates move by about 3 to 4 working days (a guess). | after S6, before the pilot ("all as recommended") |
| D11 | Which models | Fable 5.2 reviews the plan amendment once; Opus 5.5 builds, and a fresh Opus agent reviews the build. Cost: one Fable run out of the usage limit the maintainer saves. | "Fable 5.2 reviews the plan amendment once; Opus 5.5 builds." |
| D12 | Whether a comment on this project's own GitHub issues and ClickUp tasks stops the work | No stop: such a comment is a record of the work, and `AGENTS.md` asks for one at each change of state; an email or a message to people (mail, chat, a comment on another project's tracker) still stops. Cost: each comment notifies whoever watches the issue or task before the human has seen it; a wrong comment can be edited or deleted, but its notification is already sent. | no stop for a comment on this project's own issues and tasks ("1 yes") |
| D13 | Whether sign-off and the final report are one moment or two | One: the coordinator's final report is the sign-off. It holds P2's defend-it brief (what changed, why, how it was checked, what could still be wrong, what was not checked), the decisions list and the actions that cannot be undone, and the human answers once. S7 (#233) builds sign-off that way. Cost: one long report at the end in place of two shorter ones, and the text of #233 ("hard stop 2") changes. | one moment: the final report is the sign-off ("2 yes") |

## Assumptions

1. Every coding agent the guide supports can run this. Where one cannot start other agents, the coordinator does the parts of the workers, the option agents and the verifiers itself, one after another, as the guide already does for verifiers. If it is wrong: in that agent the run is slower and its reviews are self-reviews, and the plan needs a check for that agent.
2. The list of D2 holds for every project, with the project's working branch where this repository has `v2`. If it is wrong: the list needs a part that each project sets.
3. When the coding agent's own permission settings block an action (as Claude Code's auto mode blocked a push to `v2` on 2026-12-01), that is not a stop of the guide: the coordinator goes on with the work that does not need it, and the final report gives the human the command. If it is wrong: the run waits there.
4. The dates move by about 3 to 4 working days (a guess); the plan's table of Estimated dates settles it. If it is wrong: the pilot starts later than that.

## Approaches considered

| Approach | What it costs | What it risks |
|---|---|---|
| Rewrite P2, the playbooks, `grilling.md`, `worker.md` and `cg.py` so that the rule holds in every project, with a coordinator in `/cg work` (chosen in D1) | P2, five playbooks, `grilling.md`, `worker.md`, `cg.py` (`tier`, `approve`, `evidence`, `route` and a record of the final confirmation), the gate's checks on stops and their tests; about 3 to 4 working days (a guess) | A hole in the list of actions that cannot be undone lets an agent act without asking; the gate has to prove both the stops kept and the stops removed |
| Keep the guide as it is; each project writes a rule like this repository's temporary section of `AGENTS.md` | One section of text per project | The guide and the gate keep teaching the old stops, the agent reads two texts that disagree, and a new user gets the old behaviour |
| A separate command (v1 #59, autopilot) on top of the playbooks as they are | A second way to run work, with gate checks of its own | Two ways to keep right; the default keeps its many stops; the 2026-11-12 intent set this aside |
| A setting in `.cg-docs/config.json`: today's stops, or the few of this intent | A second path through each playbook and through the gate | Twice the texts to keep right; the human called this a principle, which holds in every project |
