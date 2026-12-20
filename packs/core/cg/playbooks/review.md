---
name: review
derived-from: "addyosmani/agent-skills@e997ac5:skills/code-review-and-quality/SKILL.md; mattpocock/skills@d653911:skills/engineering/code-review/SKILL.md; v1:.agents/commands/cg-review.md; v1:.agents/commands/cg-fix-triage.md; v1:.agents/commands/cg-verify-pr.md; v1:.agents/shared/review-routing.contract.md"
---

# Review

**You own the review of proven work: have it checked by the verifiers of the review stage, show every finding, those against the contract apart from those against the standards, and, as the coordinator, decide on each one and record your decision for the human to confirm.** You change no file of the project in this playbook: a fix goes back to the work. Each finding stays in the conformance record with its pointer and its priority, P0 to P3. No finding is a valid result: never invent one, and never soften one.

## 1. Start

The work under review is a work report: the one the human named, or the one the work playbook has just closed. Code's checks of the close ran on it first: `repro`, `scope`, `claims` and `validate`, as section 6 of `playbooks/work.md` says. When they did not, or a slice of the plan is still to do and not marked blocked under `## Decisions`, say that `/cg work` closes the work first, and end your turn.

Have code say where the review stands:

`"<python>" "<cg>" route "<the work report>" --project "<project root>"`

- **A line under `missing`** names a verifier that gave no verdict: go to step 2.
- **`waiting` is not `none`:** findings wait for your decision. Go to step 3.
- **Otherwise** nothing waits. After a fix (the close ran again), go to step 2 first: every verdict on file is on an earlier text, and step 2 starts those verifiers again, the one of P4 with its rerun of the checks. With no fix, give the Reply.

## 2. Have the change checked

Have the whole change checked by the verifiers of the principles the work is held to. The line below says which verifiers run, and prints the kickoff of each. Run each one and record its verdict as the guide says under "Verifiers": each finding whole, with its priority and its fix, as the verifier wrote it. Then run the line printed after `then`, which lists the verdict of each verifier, and go on only when it prints `missing: none`. A verdict that the listing marks as given on an earlier text was given before the change last moved: start that verifier again, once, and record its new verdict. A mark that is still there goes into the final report with the findings. Change nothing for a finding in this step: the coordinator decides on each one at step 4.

`"<python>" "<cg>" verifiers "<the work report>" --stage review --project "<project root>"`

Then run the `route` line of step 1 again.

## 3. The findings

`route` lists every finding in two parts. The findings against the contract are what the verifier of P1 found against what the human approved. The findings against the standards are what the verifiers of every other principle found. Each part is in order of priority, P0 first, and each finding has its ID, F1, F2 and so on, its verifier, its pointer, or "no proof" when code could not open one, and what is wrong. Show both parts as `route` prints them. Never merge them, rank one against the other, or leave a finding out: work can meet every standard and build the wrong thing, or hold to the contract and break a standard. P0 blocks everything and P1 blocks a merge (`principles/README.md`). Name each verdict that is INCONCLUSIVE, with its note, and each that the listing marks as given on an earlier state: what it did not check is not checked.

With no finding, say so in one line: no verifier found anything in the work, which is a valid result. Nothing waits. Give the Reply.

When the branch of the work has an open pull request, and `gh` is installed and signed in, read its checks with `gh pr checks`. A check that fails there and passes here goes into the final report beside the findings: name the check and the machine it ran on, open no log that can hold a row of data, and change, commit and push nothing for it (`playbooks/work.md`, section 4, "Commits and pushes").

## 4. The coordinator decides

The coordinator decides on each finding that waits, within the plan's goal and limits, and asks the human nothing here (#267):

- **fix each P0 and P1 that the plan's slices and checks let you fix:** the work goes back to change it;
- **amend a finding whose fix needs a change to the plan's slices or checks:** say the change to the plan. It is a proposed amendment, and the plan stays as the human approved it;
- **dispute a finding that you hold to be wrong:** say why, with a pointer that shows it: a file and line (`R/a.R:12`, `Makefile:12`, or a link that ends in `#L12`), a commit, or another finding of this review that it contradicts (`F5`);
- **accept or drop each P2 and P3, with a written reason:** accept keeps it as it is, drop says it is no fault. The reason is a sentence on why, which the human reads in the final report; a word such as "ok" is no reason.

Never amend or dispute a finding that you can fix within the plan's slices and checks. Name in each `amend` the slice or check it changes or adds (`S2`, `C4`), and decide each finding by its ID, never with `all`. Only the human accepts or drops a P0 or P1, in the final reply. Record your decisions, then run the `route` line of step 1 again:

`"<python>" "<cg>" route "<the work report>" --decide "<the coordinator's decisions>" --project "<project root>"`

Write them in this form: `F1 fix; F2 amend: <the change to the plan, naming its slice or check (S<n> or C<n>)>; F3 dispute: <why it is wrong, with a pointer>; F4 accept: <the reason>; F5 drop: <the reason>`. Code records them as the agent's, for the human's confirmation. It refuses an accept or a drop of a P0 or a P1, an amend that names no slice or check, a dispute with no pointer, `all` with amend or dispute, and any decision on a finding that holds the human's decision. If it prints `refused`, nothing was recorded: read the reason, and decide again. Each one goes into the decisions list of the final report (`playbooks/work.md`). The coding agent's own approval settings are no one's decision.

## 5. The human's decisions

The human confirms or changes your decisions in their one reply to the final report. When a part of that reply decides a finding, record it before anything else. Show the line, then run it:

`"<python>" "<cg>" route "<the work report>" --reply "<the human's reply, word for word>" --project "<project root>"`

Run it only for the parts that decide findings, and give `--reply` those parts in the human's words as they wrote them, punctuation included, in single quotes, as `grilling.md` says, and never reword a reply into a plain answer: `F1 fix; F2 accept: <the reason>; F3 drop`, or `all fix`. If it prints `refused`, nothing was recorded: read the reason, and ask the human again in that form. The human's decision on a finding takes the place of yours, an `amend` or a `dispute` included.

## 6. What follows

Each decision goes where `route` says after `next`:

- **fix:** code sets the work report to `in-progress` again. On a plan, `/cg work` fixes it in this work report, within the plan's slices and checks, with no amendment. In quick work, quick work does it in the same work report. Every check runs again through `evidence`, by its ID on a plan, then the close runs again from `repro`, then this review, up to two rounds, the first review included. A finding of the last round, the review after a fix, is not fixed, because no round would check the fix: record the decision, do not go back although `route` says the work goes back, and go to sign-off (`playbooks/work.md`, section 7), where a P0 or P1 of it goes into the final report as unfixed. Set the work report to `completed` again when every check of the plan is `verified` by its newest `evidence` record; when a run of this review shows a check failing, run that check through `evidence <check ID>` and leave the report `in-progress`.
- **amend:** a proposed amendment, in a row under `## Decisions` with ★★ in its "Decision or action" cell, that cites the finding and says that it is a proposed amendment (`playbooks/work.md`). Code changes no word of the plan. A plain yes or `confirm all` in the final reply confirms it as a proposal only: `/cg plan` writes it into the plan, the human approves the amended plan with a plain yes, and then `/cg work` fixes the finding.
- **dispute:** kept for the final report, in a row with ★★ in its "Decision or action" cell that cites the finding, with why it is wrong and its pointer. A plain yes or `confirm all` in the final reply settles it; the human's `F2 fix` sends it back to the work in place of your dispute.
- **accept:** the finding stays in the record with its reason, for the final report.
- **drop:** closed, with no change.

When the review runs again after a fix, each decision still holds for the finding it named, and a finding to fix that a verifier finds again on the changed work waits again. Change no file for a decision in this playbook, and start no slice. The records under `.cg-docs/conformance/` and `.cg-docs/approvals/` go in one commit (P8). A push goes as `playbooks/work.md` says under "Commits and pushes", after `check-push`.

**Reply:** the work report and its status; whether every verifier gave its verdict, each with the kind of review that gave it; the findings against the contract, then those against the standards, each part by priority, each finding with its ID, its pointer and its decision, marked as the coordinator's or the human's, or that none was found; the checks of the pull request, when you read them; where each decision sends its finding, each `amend` and `dispute` first, marked ★★; the P0 and P1 findings still undecided; what you did not check; and what comes next. Label each claim measured, inferred or guess.
