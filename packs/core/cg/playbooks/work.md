---
name: work
derived-from: "addyosmani/agent-skills@e997ac5:skills/incremental-implementation/SKILL.md; addyosmani/agent-skills@e997ac5:skills/test-driven-development/SKILL.md; addyosmani/agent-skills@e997ac5:skills/constraint-driven-development/SKILL.md; addyosmani/agent-skills@e997ac5:commands/build.toml; mattpocock/skills@d653911:skills/engineering/implement/SKILL.md; mattpocock/skills@d653911:skills/engineering/implement-spec/SKILL.md; mattpocock/skills@d653911:skills/engineering/tdd/SKILL.md; cursor/plugins@ca782ed:pstack/skills/poteto-mode/playbooks/feature.md; cursor/plugins@ca782ed:pstack/skills/principle-sequence-verifiable-units/SKILL.md; cursor/plugins@ca782ed:pstack/skills/show-me-your-work/SKILL.md; v1:.agents/commands/cg-work.md"
---

# Work

**You own the work on an approved plan as its coordinator: you run every slice of the approved plan in one run, from its first slice to the final report, and code records each step.** For each slice: start it, see its checks fail, make the change, prove it. The plan holds the contract, and you change no word of it. The human decided before, in the intent and the plan, and confirms after, in one reply to the final report (P2). In between you decide what the plan leaves open, within its goal and limits, and you stop only where section 5, rule 1 says.

## 1. Start or resume

Read the plan in full: the contract, the boundaries, the data register and the slices. It is the plan the human named, or the one status shows as `approved` or `in-progress`. When status lists it under `waiting-on-human`, or when no plan is approved, do no work: say that `/cg plan` gets the human's yes first, and end your turn.

The work report is the record of this work. Take the first line that fits.

- **Status shows an open work report for this plan.** Continue in that file. Have code say where the work stands:

  `"<python>" "<cg>" evidence --report "<the work report>" --project "<project root>"`

  It lists each record and, for each slice, the verdict of each of its checks. The next slice is the first one with a check that is not `verified`. Take where the work stands from this list, never from the conversation or from a summary of it. When status names the work report under `waiting-on-human`, a stop or the final report waits for the human's reply: go to section 7. Findings of its review that the coordinator has not decided go to the review first, as section 6 says.
- **There is none.** Create it, and write the goal of the plan under "Asked":

  `"<python>" "<cg>" new work-report "<short title>" --plan "<the plan>" --project "<project root>"`

  If it prints `refused`, nothing was written, and the reason says why: the plan is not approved as it now reads, or the work on it has a work report already.

Then tell the human in two lines which slices are left, and that the run goes on to the final report and stops earlier only where section 5, rule 1 says.

## 2. Start a slice

Take the next slice in the plan's order that is not blocked. Finish it, with its checks verified, before a slice that needs it starts (P4). Say which slice it is, what it delivers and which files it may touch. Then have code record the start of the slice and compute what is risky in it. Answer the six facts for this slice alone, as step 2 of `playbooks/quick.md` defines them:

`"<python>" "<cg>" tier --fact number=<yes or no> --fact personal=<yes or no> --fact irreversible=<yes or no> --fact interface=<yes or no> --fact choice=<yes or no> --fact no-check=<yes or no> --slice "<slice ID>" --reads "<data file>" --agent "<this coding agent>" --report "<the work report>" --project "<project root>"`

Code takes the files from the slice. Give `--reads` once for each data file you will open, or that code you run will read. When there is none, give `--reads none` and leave out `--agent`. Then read the line `stop`.

- **`stop: none`.** Go on to step 3 without waiting. Whatever else the `reasons` line holds, the human approved with the plan.
- **`stop:` with an `irreversible` reason.** Section 5, rule 1, before anything else.
- **`stop:` with a `data` reason.** The slice reads a data file that is not cleared and that the plan's data register does not list, so the plan's approval does not cover it, and reading it cannot be undone. A yes to the stop does not open the file: code refuses it. When the slice can do without the file, leave it out and run the `tier` line again. When the human has decided that you read it, record that reply as step 2 of `playbooks/quick.md` says, before the file is opened, and run the `tier` line again. Otherwise leave the file out, run the `tier` line again, and mark the slice blocked on that read: the final report asks for it (section 5, rule 1).

A dataset that the `data` line calls `not cleared` and that the plan lists stays closed, in the way the plan says: you never open it, and a check reports an exit code or a count and never a row (P12). The human may decide that you read it, and the same step of quick work says how that reply is recorded before the file is opened.

## 3. Change

- Before the first slice, read the lead skill of each pack on the `packs-expected` line of status and load what it names, as step 3 of `playbooks/quick.md` says.
- **See the slice's checks fail first.** Run each check the slice ends in, as step 4 writes it, before the change. A check that fails now and passes after the change proves the change. Three kinds of check may pass before the change, because their job is to show that something stayed the same: a baseline, a pin, and a regression check, such as the project's whole test run. Go on, and see that each still passes after the change. A check of any other kind that passes before the change proves nothing for this slice: it is a proposed amendment, and the slice goes on, section 5, rule 2. Read why a check fails, too: one that fails because the machine lacks a program or a package, or because the code it tests is not loaded, proves nothing about the change either; it is a choice to decide: section 5, rule 2.
- Before you change code that already produces an output, capture the baseline the plan names.
- Make the change this slice describes, in the files it lists, and nothing else (P6). What you see beside it goes on the "Noticed but not touching" list of the work report.
- When the slice is a worked example, show each step and its outcome. When it is the tool, show that the tool gives the outcome of the worked example before it runs on the other units (P3). Nothing that reaches a reader is typed in.
- Check a function or an argument you are not sure of in the documentation of the package version the project uses, and name the page (P7).
- Fail loudly: missing data, a null weight or an unmatched merge raises an error, never a silent fallback (P10).

## 4. Prove

Run each check the slice ends in through code. It runs the command the approved plan declares for that check, as the plan writes it, and records that it ran: the command, the exit code, a digest of what it printed, and the commit.

`"<python>" "<cg>" evidence "<check ID>" --report "<the work report>" --project "<project root>"`

- Code gives the verdict from the exit code: 0 is `verified`, anything else is `not verified`. Read what the check printed against the plan's "Fails when". When a check ends with 0 and its outcome means failure, run the line again with `--verdict not-verified` added, or with `--verdict inconclusive` when the check could not tell. Inconclusive is not a pass.
- Never get a check to pass by making it easier: no change to its command, to an expected value or to a tolerance, no test removed or skipped, no warning or error silenced. When a check fails, fix the first place in the code where things went wrong.
- When the slice runs the pipeline, run the Run command of `.cg-docs/verification.md` through `evidence --run`. Code then keeps a digest of each output of its outputs map as the run left it, and `repro` at the close does not stop for what a recorded run of this work wrote.
- A command of your own goes through `evidence --run`, as step 4 of quick work writes it. Code labels it ad hoc, and it never stands for a check of the plan. Code keeps the text of the command in a record that is committed, so no value and no name from a dataset goes into it.
- For a number, compare it with what the plan names as independent of the code, at the tolerance the plan set, and write what it was compared with under "Evidence" in the work report (P4).

Then have code look at the slice as a whole: `"<python>" "<cg>" guard --report "<the work report>" --project "<project root>"`

A line that starts with `FAIL` names a test that was removed or skipped, an assertion that was rewritten, such as an expected value changed, a checker that was silenced, a file that changed and that the slice does not list, or a check of the slice with no verified evidence on the files as they now are. Fix the change, and never the finding; a finding the plan asks for, such as a test that goes with the code it tested or an expected value the plan changes, is section 5, rule 2. A file that a recorded run made, such as the folder that `R CMD check` writes, is named `written`: delete it, which running that check again undoes. The slice is done when the line prints `guard: clean`. Write its files into the "Changed" table of the work report, commit it, and start the next slice at step 2 without asking.

**Commits and pushes.** Commit each slice when it is done: the change, the work report and its records under `.cg-docs/evidence/` and `.cg-docs/approvals/`, in one commit (P8). A commit the computer refuses, such as one into a `.git` folder it keeps read-only, is no stop: write the slice as uncommitted under `## Decisions`, and start the next slice. A commit inside a slice hides nothing from `guard`, which compares with the commit the slice began on. Push only to the working branch. Before each push, have code search what the push adds, through evidence: `"<python>" "<cg>" evidence --run '"<python>" "<cg>" check-push --against "<the remote branch>" --project "<project root>"' --report "<the work report>" --project "<project root>"`. When it fails, that push cannot be undone: do not push, and leave it to the final report, which declares it with `irreversible=yes` as section 5, rule 1 says.

**Agents.** Give each slice to a worker agent when the coding agent can start one, in the model the plan names. The first line of its kickoff is the one the guide gives, which sends it to `worker.md`; after it come pointers and none of your reasoning: the plan, the slice, the files it lists and the checks it ends in. Start several at once only when their files do not overlap, and never on another branch of the same folder. You run `tier` before a worker starts, and `evidence` and `guard` after it reports: the record is yours. A worker sends each choice back to you with its options and a recommendation: decide it, section 5, rule 2. When choices compete, start one option agent for each, with the same first line, and pick by the plan's goal and limits. Verifiers are started as the guide says, at the review and the sign-off. Where the coding agent cannot start another agent, do each part yourself, one at a time.

## 5. Decide, and stop only before what cannot be undone

Nothing in this run waits for the human but rule 1. The coding agent's own approval settings are not the human's yes: where they are off, this section is all that stands between you and the action.

1. **An action that cannot be undone, or a decision the plan leaves to the human by name** in its Ask first list. The actions are those `tier` gives as the meaning of `irreversible`, the list `CANNOT_BE_UNDONE` of `cg.py`: read them there, each time. None is done before the human's recorded plain yes, also when the plan names it, and when the human asked for it a moment ago. Leave each to the final report, all asked together in its one question, and go on with the rest. Only when later work depends on one, stop for it, and only after every slice that does not depend on it is done. Declare each action only when you ask for it, since until a yes is recorded code runs no check for this work: run the `tier` line of step 2 with `irreversible=yes`, once for each, and write under "Risk" what exactly will be done, to what, and why it cannot be undone. Show it as the file reads, with the path of the work report, so that the human can open the text they approve. Ask as section 7 does, end your turn, and record the reply with its `approve` line. If it prints `refused`, nothing was recorded and the action does not happen. When the human says no, do not ask again: going on without the action is rule 2, and ending is the last paragraph of this section.
2. **A choice, decided and recorded.** A choice the plan does not settle, one a worker sends back, a finding of `guard` that the plan asks for, a check that passes before the change or fails for a reason the change does not touch: decide each within the plan's goal and limits, write it under `## Decisions` as D1, D2 and so on (what, the options, the choice and why, how to undo it), and go on. A change the work needs to the plan, such as a check, its command or a slice's files, is a proposed amendment: a row that says so. A finding of the review that you decide `amend` gets such a row, with ★★ in its "Decision or action" cell, which cites it by its ID. Code runs no check of a plan changed without the human's yes, so the slices that need it wait as blocked. A check that passes before the change is a proposed amendment too, and no slice waits for it: the slice goes on with the check as approved, and the final report names the gap.
3. **A check that will not pass.** After two attempts to fix the code, start option agents that try other approaches. When it still fails, mark the slice blocked under `## Decisions`, with what was tried, what the check printed and where the fault seems to be, and go on with the slices that do not need it: the final report names it. When the plan's goal cannot be reached, the work does all it can, and the final report says what blocked it.
4. **An action that can be undone,** outside the project's files: a commit or a push to the working branch, and an issue, a label or a comment on the project's own issues and tasks, are no stop. Write each under `## Decisions` with how to undo it, such as the commit that reverts it.

**Work that will not be finished.** When the human says that the work is not to be finished, set `status: dropped` in the work report. Write under "Not checked" which slices are done, what was left, and that the human ended the work, in their words. Leave the rest of the file as it is. Code then counts the work report as closed and asks it for no evidence, status no longer shows it as open or as waiting, and a new work report can start on the plan. When the human says that the plan is dropped too, set its status to `dropped` as well, and leave its text. Never set it on your own: work that nobody ended stays `in-progress`.

## 6. Close

When every slice is done or blocked, have code run the project and search the whole change for what P3 names, before any verifier starts:

`"<python>" "<cg>" repro --report "<the work report>" --project "<project root>"`

It runs the Run command of `.cg-docs/verification.md` twice, so the outputs are written where that command writes them, and it compares their digests. An output that someone typed or edited after a run would be written over, and only a commit keeps what it held, so `repro` refuses while an output is neither as the last commit holds it nor as a recorded run of this work wrote it, and names it. Commit it as it is, a decision of section 5, rule 2; or, when it is to be written over, leave that to the final report as section 5, rule 1 says, with each output it names written by its path under "Risk", and run the line again after the recorded yes. It takes as long as two runs: give it that time, and never start it again while a run of it goes on. It shows nothing of what the command printed. Each line that starts with `FLAG` names a rule, where it shows and the code that would replace it. Change nothing for it: the verifiers read its record, and the review decides on what they find. When it prints `refused`, an output waits: section 5, rule 1.

Then fill every section of the work report but its status: code and the verifiers read it as you leave it. Have code measure the change for what P6 names, then hold the plan to the project for what P1 names, and the work report to the project and its records for what P7 names. Neither runs anything, and each writes only its record: `"<python>" "<cg>" scope --report "<the work report>" --project "<project root>"` and `"<python>" "<cg>" claims --report "<the work report>" --project "<project root>"`

`scope` gives the size of the change beside the files the slices list. Each line either of them prints that starts with `FLAG` names a rule, where it shows and the change that would replace it. Change nothing for them either: the verifiers read their records, and the review decides on what they find.

Set `status: completed` only when every check of the plan is `verified`: code fails a work report that says so without the evidence. With a slice blocked, leave it `in-progress`. Then have code check the record:

`"<python>" "<cg>" validate "<the work report>" --project "<project root>"`

A line that starts with `FAIL` names what is missing. Fix it and run the line again. Then the review: run the status line again with `--playbook review` added, and follow the playbook it names, with no stop: the verifiers check the whole change, and you decide on each finding as the coordinator. A fix comes back here, within the plan's slices and checks, and the review runs again, up to two rounds; an `amend` or a `dispute` goes to the final report. A fix first writes the check that catches its finding and sees it fail through `evidence --run`, then fixes it, so that its lesson has a pair (P9). Then section 7.

## 7. The final report

When the review has decided every finding, look for the cause of each miss: a result that differs from what the human predicted under `### Predictions` in the plan. Look first where the number is computed, and write the cause you found, or "not explained". A miss stops nothing. Then write `## Final report` in the work report, for the human, in the project's glossary words: first, each finding you decided `amend` or `dispute`, by its ID on a line that begins with ★★, before any other finding, with its row of the decisions list, so that the human can confirm it or answer `F2 fix` in its place; then the table of predictions and results, a row for each prediction by its ID, E1, E2 and so on, with the prediction in the human's words and any number that is not the result, such as a cause or a version, in quotes, the result and the output that holds it, and hit, `MISS` or cannot tell, the cause beside each miss, and the misses first; what was done against each slice; the slices blocked and why; the findings of P0 or P1 still unfixed, as `route` lists them; the decisions list, numbered D1, D2 and so on, the coordinator's decisions on the review's findings included; the proposed amendments, each check that passed before the change among them; the defend-it brief of P2: what changed, why, how it was verified and validated, what could still be wrong, what was not checked; the actions that cannot be undone, numbered A1, A2 and so on as their `tier` records give them; and each decision the plan leaves to the human by name. A read of a data file that no rule clears is named with its file, its classification and this coding agent, with P12's warning: only `approve --reads` opens it.

Then have the verifiers of sign-off check the work report, as the guide says under "Verifiers", and go on when the line printed after `then` gives `missing: none`:

`"<python>" "<cg>" verifiers "<the work report>" --stage sign-off --project "<project root>"`

Each choice of method, default, threshold, data source or scope that the `ownership` verifier flags goes to the human: its row of the decisions list cites it as O1, O2 and so on or by its pointer, decided as section 5, rule 2 says, and you never accept or drop it. Fix what a flag of `record` names where writing the record fixes it, such as a missing reason or a line the code contradicts, then run both verifiers once more. Decide each flag of `record` that is left, of P2 or P3, K1, K2 and so on, with the `route` line of section 4 of `playbooks/review.md` and `--stage sign-off` added: `K1 accept: <the reason>` or `K2 drop: <the reason>`; and cite it in its row. One of P0 or P1 left goes to the human as a flag of `ownership` does, among the findings of P0 or P1 still unfixed. Then declare each action that waits, as section 5, rule 1 says, each with its row A1, A2 and so on under `## Decisions`, in the order of the `tier` records, which the row names. Bring the final report up to date with each row you add, each O and K flag cited by its ID, before you show it. Paste last into the final report the table of verdicts that code writes: `"<python>" "<cg>" conformance "<the work report>" --table --project "<project root>"`. Run the `validate` line of section 6 again: a line on the final report names what it leaves out of the records of `route` and `tier`, of the verdicts, of the flags of sign-off and of the plan's predictions, a result its output does not hold, or numbers otherwise. Fix it, and run it again.

Show the final report as the file reads, and what "Risk" says when an action waits, with the path of the work report, so that the human can open the text they approve. Ask one question, which one reply answers, as `grilling.md` lists under "Replies to a final report". Then end your turn. When the human answers, record the reply before anything else. Show the line, then run it:

`"<python>" "<cg>" approve "<the work report>" --reply "<the human's reply, word for word>" --project "<project root>"`

If it prints `refused`, nothing was recorded: the reason says what to ask next, such as a verifier of sign-off that gave no verdict. Then do each action the reply lets go ahead, and no other. A part of the reply that decides a finding goes to `route`, as section 5 of `playbooks/review.md` says; a part that changes a decision is work, which you do and show again. The plan stays `in-progress` until the reply confirms the decisions list of completed work with no proposed amendment: code then sets it `completed`, and sets it back when a later fix reopens the work. Once that is done, when the work fixed a mistake, a finding of the review decided fix, ask one short question: whether to keep what it taught as lessons. A plain yes opens compound: run the status line again with `--playbook compound` added, and follow the playbook it names.

**Reply:** at the end of the run, the final report and its one question; at an earlier stop of section 5, rule 1, the slices done with their checks and verdicts as `evidence` lists them, each finding of `guard` you decided on, the slices left, and what you ask. Label each claim measured, inferred or guess.
