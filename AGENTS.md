# Working in this repository

This branch, `v2`, builds Compound GPID 2.0. Read `docs/v2/HANDOFF.md` first: it gives the state of the build, the order to read things in, and the working rules.

The block below is the pointer block that setup writes into every project (`packs/core/cg/templates/pointer-block.md`). It is here so that `/cg` can run in this repository; which tasks use it is under "Which way to build a task". A test keeps the two copies the same.

<!-- cg:start (written by Compound GPID setup, which replaces what is between these two markers) -->
## Compound GPID

This project is run with Compound GPID. The record of the work is in `.cg-docs/`, never in the conversation.

- Before you change a file in a new session, see where the work stands. Read `~/.cg/launcher.json` and run `"<python>" "<cg>" status --project "<this folder>"` with the two paths it holds (in PowerShell, put `&` first). If that file is missing, say that Compound GPID is not installed on this machine, and carry on.
- Only the guide opens a playbook or writes a work report, and the human starts it by typing `/cg`. When they ask for a change in a message that holds neither `/cg` nor `$cg`, begin your first reply in the conversation with this sentence: "`/cg` would run this change with checks and a record." Then do what they asked.
- Never infer an approval from an earlier conversation. The project's `GLOSSARY.md`, when it has one, fixes its words.
<!-- cg:end -->

## ClickUp

This project is bound to the ClickUp task [Compound GPID](https://app.clickup.com/t/868hrz0p4) by `.clickup/project.json`. When that file exists, load the ClickUp project and task skills (`clickup-bind-project`, `clickup-work-task`, `clickup-github`) before task work. Verify the bound task and route CLI/MCP operations before writing.

- Each v2 milestone is a subtask of that task, and each task of a milestone (0.1, 1.1, ...) is a subtask of its milestone. Each one links to its GitHub milestone or issue, and the GitHub side links back.
- Review these subtasks whenever the state of the work changes: a task starts, is built, is reviewed, waits on the maintainer, or is accepted; a date moves; or the scope changes. Update the status, the dates and the description, and add a comment to the activity that says what changed and why, with links to the commits, pull requests and branch.
- When new work appears, open its GitHub issue first (label `v2`, the right milestone), then add a subtask under its milestone, with the same links both ways. Do not wait to be asked.
- Statuses: `to do`, `in progress`, `in review` (finished, waiting for the maintainer's acceptance and the close of the issue) and `done` (accepted and closed). Do not use `backlog` for v2 work. Assign v2 subtasks to the maintainer.
- Dates are tentative. When one moves, change it in ClickUp and say why in a comment.

## Commits

Commit often, without waiting for the maintainer's yes: small commits with conventional messages on `v2`, unfinished work included. In this repository this overrides the guide's "commit only when the human asks". Commit only the files your own session changed, because another session may be working in the same checkout. Ask before touching `main`, tags or other branches. The other working rules are in `docs/v2/HANDOFF.md` under "Working rules agreed with the maintainer".

## Which way to build a task: the regular way or `/cg`

The maintainer decided on 2026-12-06 (D6 of #271's brainstorm) and 2026-12-07: `/cg` takes longer, so the rest of 2.0 is built the regular way, and `/cg` is used only where a task needs it. The regular way: the GitHub issue, `docs/v2/HANDOFF.md`, one build agent, one fresh review agent, the gate as the test, and one final report that the maintainer answers once.

When the maintainer asks for a task and does not type `/cg`, assess it first, in a few minutes, from the issue and the files it touches. Tell the maintainer the way in one line, with the reason, such as "Way: regular, because the issue says what done is and the approach is settled". Put the same line in a comment on the issue. Assess again if the scope changes during the work. When the maintainer types `/cg`, that is their choice: run it.

- **Regular, the default.** The issue says what done is, and the approach is settled. When one or two decisions are open, ask them in plain words, each with your recommendation, and build once they are answered. Give the line and go on, without waiting.
- **`/cg brainstorm`, then regular.** The goal or the scope is unclear, or several decisions that depend on each other would change what is built. The brainstorm interviews the maintainer and records the decisions with their yes. The build then runs the regular way, as #271's did. Ask before you start it.
- **Full `/cg`.** Only for a dogfood run: the task uses a part of `/cg` that no real task has used yet, and fits in about half a day. Label its issue `cg-run` and tag its ClickUp task `cg-run`, and file what slows the run down as a `dogfood` issue. Ask before you start it.

None of these is a reason for `/cg` by itself: an action that cannot be undone (it waits for the maintainer's yes either way), a large change, or a change to text that decides how agents behave.

## Work and review without stops (temporary, until #267 is done)

The maintainer decided on 2026-12-02 (#267): the human decides in `/cg brainstorm` and `/cg plan`, and confirms at the end; `/cg work` and `/cg review` run alone in between. Until #267 rewrites the guide, this section overrides, in this repository, the guide's playbooks and an approved plan's Ask first list where they differ. Brainstorm and plan keep their questions and their yes.

- **One run, every slice.** One `/cg work` runs every slice of the approved plan in its order, without asking to go on. The agent the human started is the coordinator. It dispatches worker agents to build slices (in parallel only when their files do not overlap, and never switching branches in this checkout), option agents when choices compete (it picks by the plan's goal and limits), and fresh verifier agents that did not build what they check. Models as the plan says; Fable 5.2 only where the plan or the maintainer names it.
- **The only stop: an action that cannot be undone.** A merge into `main`; a tag or a release; publishing a package, a dataset, a report, a site or an announcement; an email or a message to people; deleting data or a file that no commit or copy holds; rewriting shared git history; changing access or credentials; transferring or renaming the repository; reading a dataset the plan's data register does not clear. For these alone answer `irreversible=yes` in `tier`, and `work.md` rule 1 applies. Every other action is `irreversible=no` and goes on: commits and pushes to `v2`, issues, labels, comments on this project's issues and ClickUp tasks, ClickUp tasks and dates, files in the project. The work report records each with how to undo it.
- **One question for all of them.** Leave each action that cannot be undone to the final report, declared together in one `tier` record with `irreversible=yes`, so that one plain yes covers them. Stop earlier only when later work depends on one, and then only after every slice that does not depend on it is done. Closing an issue or marking a ClickUp task `done` also waits for the end; set `in review` meanwhile.
- **What used to stop is decided and recorded.** A choice the plan does not settle, a `guard` finding, an item of the plan's Ask first list that is not an action above, a check that still fails after two attempts (try other approaches; then mark the slice blocked and go on with the slices that do not need it): the coordinator decides within the plan's goal and limits, writes it in the work report under `## Decisions` (what, the options, the choice, why, how to undo), and goes on.
- **The plan's text stays as approved.** Code runs no check of a plan changed without the human's yes, so a change the work needs (a check, its command, a slice's files) goes under `## Decisions` as a proposed amendment. The coordinator finishes every slice it does not block and brings it to the end.
- **Review runs alone.** Fresh reviewers review; the coordinator fixes each P0 and P1 finding that the plan's slices and checks allow, up to two rounds, and decides accept or drop for each P2 and P3 with a reason. A P0 or P1 it cannot fix inside the plan, it decides `amend` (a change to the plan, naming its slice or check) or `dispute` (why the finding is wrong, with a pointer); it never accepts or drops one. `route --decide` records each decision as the coordinator's (`F1 fix; F2 amend: <the change to S2>; F3 dispute: <why, at file:line>; F4 accept: <reason>; F5 drop`), and the final report lists each amend and dispute first, marked ★★. The human's one reply confirms them, or decides a finding in the coordinator's place (`F3 fix`).
- **The end: one report, one reply.** What was done against each slice; the decisions, numbered, with those worth a second thought marked; the proposed amendments; the actions that cannot be undone, for one plain yes; and the reply forms. The human answers once, `confirm all` or numbered changes, and the work report quotes the reply word for word.
