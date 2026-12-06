# ADR 0014: Work and review without stops: the human decides before and confirms after (#267)

Date: 2026-12-04. Status: proposed in slice S32 of the 2.0 release plan (`.cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md`), as the working version. It waits for the maintainer's acceptance. Before 2.0 it changes by amending this record.

## Context

Until #267 the guide stopped the work for the human's yes many times between an approved plan and its end: before a push to the working branch, a comment, a check that failed twice, a change to the plan, an item of the plan's Ask first list, a `guard` finding, and at the review, where section 4 of `playbooks/review.md` was a hard stop for the human's decision on each finding. On 2026-12-01 slice S1 of the 2.0 release stopped three times for actions the approved plan named, each of which could be undone. The maintainer asked for the opposite: "let the agent work by itself as much as possible, yet having taken all the important decisions before that."

The decided intent is `.cg-docs/brainstorms/2026-12-02-work-and-review-without-stops.md`, with thirteen decisions (D1 to D13), each the maintainer's. Until the guide holds the rule, a temporary section of `AGENTS.md` applies it in this repository; slice S36 removes it. This record states the rule as slices S28 to S36 build it, and in detail the part S32 builds: the review.

## Decision

### The rule

**The human decides before and confirms after. In between, the agent works alone and asks only before what cannot be undone.** It is principle P2, rewritten (D1), not a principle beside it. In `/cg brainstorm` and `/cg plan` the human takes every important decision, and the plan holds the rules for choosing between options and the choices it expects (D7). Then one `/cg work` runs every slice of the approved plan: the coordinator dispatches worker agents to build, option agents when choices compete, and fresh verifiers to check; it decides what the plan leaves open within the plan's goal and limits, records each decision with its options, its reason and how to undo it, and goes on (D4). A check that still fails after other approaches marks its slice blocked, and the other slices go on (D5). The plan's text stays as approved: a change the work needs is a proposed amendment. The run ends with the final report, which is the sign-off (D13), and the human answers it once.

### What cannot be undone

These are the only reasons to stop (D2, R70), as the constant `CANNOT_BE_UNDONE` of `cg.py` holds them; `tier` gives them as the meaning of `irreversible`, and `quick.md` and rule 3 of `worker.md` name each:

1. deleting or overwriting data or a file that no commit or copy holds.
2. a merge or a push into main or into another shared branch that is not the working branch.
3. a tag or a release.
4. publishing a package, a dataset, a report, a site or an announcement.
5. an email or a message to people, a comment on another project's tracker included.
6. rewriting shared git history.
7. changing access or credentials.
8. a transfer or a rename of the repository.
9. reading a dataset that no data rule and no data register of the plan clears.
10. changing a database or a store outside the project, other than this project's own issues, labels, comments and ClickUp tasks and dates.
11. a push that cg.py check-push fails on.

Not on the list, so no stop, each recorded with how to undo it: a commit or a push to the working branch, an issue, a label, a comment on this project's own issues and tasks (D12), a ClickUp task or date, a file in the project. The actions on the list wait for the final report and are asked for there together, in one question (D3); an earlier stop comes only when later work depends on one, after everything that does not. Only a plain yes, recorded by code, lets one go ahead (D8). Reading a dataset the data register does not clear stays a decision of its own, recorded with `cg.py approve --reads`.

### The review decided by the coordinator (S32)

- **`route --decide "<the coordinator's decisions>"` records the coordinator's decision on each finding** (R78), in the form the human's reply takes: `F1 fix; F2 accept: <the reason>; F3 drop: <the reason>`. The record keeps the words with `"by": "agent"`, on the record and on each decision, and no name or email: git's name is the maintainer's, and the agent's decision is not theirs. An accept and a drop each need a written reason; a fix needs none. The listing marks each such decision "the coordinator's, for the maintainer's confirmation", and the JSON gives `by` for each finding.
- **`route` refuses the coordinator's accept or drop of a P0 or a P1** (R79), one by name or through `all`, and records nothing of that call. The coordinator fixes each P0 and P1. A P0 or P1 it holds to be wrong, or whose fix the plan's slices and checks do not allow, stays undecided (changed by #271: see Changes), and the final report names it for the maintainer, who alone may accept or drop it.
- **A fix goes back to the work within the plan's slices and checks, with no amendment** (R80). `route` sends a fix on a plan to `/cg work`, in the same work report, and no longer to `/cg plan` for an amendment that the human approves; a completed work report goes back to `in-progress`, as before. A fix that needs a change to the slices or checks is a proposed amendment under `## Decisions`. The playbook runs the review again after a fix, up to two rounds.
- **The maintainer's own decisions still go through `route --reply`**, from the parts of their reply to the final report that decide findings, with every rule of #232 on a plain answer. The newest decision on a finding counts, so the maintainer's replaces the coordinator's. A decision of the human may accept or drop a P0 or a P1.
- **The texts match** (R84): `review.md` section 4 is "The coordinator decides", in place of the hard stop; `verifier.md` says the coordinator decides on each finding by its priority; the review template's last column is the coordinator's decision, which the human confirms or changes.

## Approaches set aside

From the intent (its "Approaches considered"):

- **Each project writes a rule like the temporary section of `AGENTS.md`**, and the guide stays as it was: the guide and the gate keep teaching the old stops, the agent reads two texts that disagree, and a new user gets the old behaviour.
- **A separate command, v1's autopilot (#59)**, on top of the playbooks as they were: two ways to keep right, the default keeps its many stops, and the coordinator intent of 2026-11-12 had set it aside.
- **A setting in `.cg-docs/config.json`** that chooses the old stops or the new few: a second path through each playbook and through the gate, twice the texts to keep right; the maintainer called the rule a principle, which holds in every project.

In the design of `route` (S32):

- **The coordinator's decisions through `--reply` with a flag that says who decided**: one argument would hold the words of two authors, and a reply under git's name would read as the maintainer's.
- **The coordinator's record under git's name and email**, as the human's is: it records the agent's decision as the maintainer's, the wrong result of check C102.
- **Letting the coordinator accept or drop a P0 or P1 with a reason**: P0 blocks everything and P1 a merge, and the intent (D6) has them fixed; a hole there lets a blocking fault reach the final report as decided.
- **A fix through `/cg plan`, as before**: every fix would stop the run for an amendment and the human's yes, which is the stop #267 removes.

## Consequences

- `cg.py` grows by 16 lines for `route` and `the_answer` (3,276 to 3,292 of its 4,000).
- A finding of the review no longer waits on the human in the middle of the work; `route` exits 0 once the coordinator has decided each one.
- The final report (`work.md`, S33) and `approve` on it (S31) read the decisions `route` records as the agent's.

## Open

- Status still words a finding with no decision as one on which "the human decides" (`cg.py`, the `waiting-on-human` list); slice S31 changes status.
- The gate's step R reads the `reply` of each route record; a record of the coordinator has none, until S35 changes the step.
- Code does not count the rounds of fix and review; the playbook says up to two.

## Changes

- 2026-12-06, #271 (intent `.cg-docs/brainstorms/2026-12-05-a-coordinator-s-amend-decision-for-a-p0-or-p1-finding.md`, from gate rerun 27). A P0 or P1 that the coordinator holds wrong, or whose fix the plan's slices and checks do not allow, no longer stays undecided. `route --decide` takes two more decisions of the coordinator, at any priority: `F2 amend: <the change to the plan>`, a proposed amendment in a row under `## Decisions` that cites the finding, and `F3 dispute: <why it is wrong, with a pointer>`, where the pointer is a file and line, a commit or the finding it contradicts; code checks its form, not that it is right. R79 stands: the coordinator still accepts or drops no P0, P1 or P? finding, and only it amends or disputes. A finding so decided waits no more, in `route` or in `status`, and step R of the gate counts it. `validate` wants each one cited in a row marked ★★, an amend's as a proposed amendment, and the final report lists them first. A plain yes or `confirm all` settles them; the human's `F2 fix` takes the place of either, and `approve` takes such a part of the final reply as a change that confirms nothing. An amend the human confirms changes the plan only through `/cg plan` and a plain yes. Set aside: passing an undecided P0 or P1 that the final report names (approach B), and lifting R79 for a drop with a pointer (approach C).
