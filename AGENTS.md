# Working in this repository

This branch, `v2`, builds Compound GPID 2.0. Read `docs/v2/HANDOFF.md` first: it gives the state of the build, the order to read things in, and the working rules.

Read the [current 2.0 plan](.cg-docs/release/2.0.md) after the handoff. Its dated amendment governs the work order, prerequisites, acceptance and delegation. The old local `ROADMAP.md` and `roadmap.json` belong to version 1. Ignore them. The release plan leads, ClickUp shows progress and GitHub holds the evidence. Keep the ClickUp order field empty.

The block below is the pointer block that setup writes into every project (`packs/core/cg/templates/pointer-block.md`). It is here so that `/cg` can run in this repository; which tasks use it is under "Which way to build a task". A test keeps the two copies the same.

<!-- cg:start (written by Compound GPID setup, which replaces what is between these two markers) -->
## Compound GPID

This project is run with Compound GPID. The record of the work is in `.cg-docs/`, never in the conversation.

- Before you change a file in a new session, see where the work stands. Read `~/.cg/launcher.json` and run `"<python>" "<cg>" status --project "<this folder>"` with the two paths it holds (in PowerShell, put `&` first). If that file is missing, say that Compound GPID is not installed on this machine, and carry on.
- Only the guide opens a playbook or writes a work report, and the human starts it by typing `/cg`. While it waits for an answer in this conversation, each message goes to the playbook that asked, a correction as much as a plain yes: do with it what the playbook says, unless they say to go on without the guide. Otherwise, when they ask for a change in a message that holds neither `/cg` nor `$cg` (nor a pack's track alias, such as `/cr`), do three things in this order: say this sentence first, before any tool call or question: "`/cg` would run this change with checks and a record."; then run the status check above; then make the change they asked for or, when the message does not say which change, name the open work that status shows, say that only `/cg` goes on with it, and ask.
- Never infer an approval from an earlier conversation. The project's `GLOSSARY.md`, when it has one, fixes its words.
<!-- cg:end -->

## ClickUp

This project is bound to the ClickUp task [Compound GPID](https://app.clickup.com/t/868hrz0p4) by `.clickup/project.json`. When that file exists, load the ClickUp project and task skills (`clickup-bind-project`, `clickup-work-task`, `clickup-github`) before task work. Loading instructions requires no ClickUp calls. Verify the bound task and the authorized route before writing.

### ClickUp use by Codex and Claude Code

- Only the coordinator contacts ClickUp. Builders and reviewers use their brief, the repository and GitHub. Start with the release plan, handoff and GitHub. Opening a session, making a commit, running checks or waiting for a review costs **zero ClickUp calls**. Never poll for changes or test the allowance.
- Record each material decision or change when it happens in [Pending ClickUp updates](docs/v2/HANDOFF.md#pending-clickup-updates). Keep one entry per affected record with the intended result, reason and evidence. Include decisions made in conversation. Combine later changes without losing decisions. Check whether the parent milestone, project or dependent tasks also need a change.
- Before skipping or closing a round, compare the plan, decisions, commits and GitHub issue activity (including closures) since the recorded comparison with that list. Add omissions. Save the revision and time covered only after accounting for every change. A saved comparison does not confirm a ClickUp update.
- Combine routine progress into **one update round per active workday**, at the day's handoff. Skip it if nothing is pending, no outside change is known and the weekly check below is not due. Act sooner for an explicit request, a new issue to link, acceptance, a blocker needing a person, or a change to dates or scope that affects other work. Include any pending changes for the same task.
- In that round, look for outside edits with one project-scoped request for changes since the last successful check, if supported. Otherwise read only affected tasks by known ID and the minimum required project context. Reuse verified results within the round. Request several records together when possible. Read activity only for a relevant change, a conflict or a required verification. Preserve others' edits.
- Once in each active week, use the same round to look for edits made directly in ClickUp, even with no pending changes. Prefer a single project-only listing of IDs, statuses, due dates and update times including closed tasks and subtasks. Compare locally with the plan and GitHub. Inspect details only for differences or edits since the last covered time. If the list includes other projects, check one affected or least recently checked milestone and its subtasks instead. Record coverage and rotate. Never treat a partial result as complete.
- For each affected subtask, verify its parent, GitHub link, status, dates, next action, blockers and empty order field. Check the milestone summary against its children and the project summary against affected milestones. An early start can be recorded without moving a planned date. Keep conflicting edits pending until resolved.
- Compare first. Send only changed fields together where supported. For each changed task, leave one short activity comment covering the outcome, why it changed and relevant GitHub links. Skip identical updates and repeated comments. Keep all authorization, duplicate prevention and read-back checks for writes, including comments.
- In the handoff, keep the last verified time and scope, any pending issue IDs and changes, and any reported reset time. Save no raw responses or personal details. On the first limit error, stop all ClickUp calls until the reported reset. If no reset is given, defer to the next workday. Continue on GitHub. Check pending items against live records before retrying any uncertain writes. Mark each entry verified only after reading back the intended fields and activity or confirming they already match. Record the time and evidence. Carry failures and unverified items into the next round, even if the scheduled run never starts. Report any remainder at handoff. Do not declare alignment with unresolved entries.
- Reserve a full project comparison for release checks, an explicit request or evidence of a widespread mismatch. A routine update cannot certify the release.

### Task records

- Each v2 milestone is a subtask of that task, and each task of a milestone (0.1, 1.1, ...) is a subtask of its milestone. Each one links to its GitHub milestone or issue, and the GitHub side links back.
- At the next applicable update, reflect the latest status, next action, blockers, dates, scope and evidence. Combine intermediate changes to the same task.
- When new work appears, open its GitHub issue first (label `v2`, the right milestone), then add a subtask under its milestone, with the same links both ways. Do not wait to be asked.
- Statuses: `to do`, `in progress`, `in review` (built, waiting for its review and for green checks) and `done` (accepted and closed). Do not use `backlog` for v2 work. Assign v2 subtasks to the maintainer. Close an issue and set its subtask `done` once the task is accepted, as "The rest of 2.0" below says; set `in review` meanwhile.
- Dates are tentative. When one moves, change it in ClickUp and say why in a comment.

## Commits

Commit often, without waiting for the maintainer's yes: small commits with conventional messages on `v2`, unfinished work included. In this repository this overrides the guide's "commit only when the human asks". Commit only the files your own session changed, because another session may be working in the same checkout. Ask before touching `main`, tags or other branches. The other working rules are in `docs/v2/HANDOFF.md` under "Working rules agreed with the maintainer".

## Which way to build a task: the regular way or `/cg`

The maintainer decided on 2026-12-06 (D6 of #271's brainstorm) and 2026-12-07: `/cg` takes longer, so the rest of 2.0 is built the regular way, and `/cg` is used only where a task needs it. The regular way uses the GitHub issue, `docs/v2/HANDOFF.md`, one build agent, one fresh review agent, the gate as the test, and the decisions in the work report. Since 2026-12-15 no task waits for the maintainer's reply: see "The rest of 2.0" below.

When the maintainer asks for a task and does not type `/cg`, assess it first, in a few minutes, from the issue and the files it touches. Tell the maintainer the way in one line, with the reason, such as "Way: regular, because the issue says what done is and the approach is settled". Put the same line in a comment on the issue. Assess again if the scope changes during the work. When the maintainer types `/cg`, that is their choice: run it.

- **Regular, the default.** The issue says what done is, and the approach is settled. For the rest of 2.0, settle reversible choices under the coordination rules below. Give the line and go on, without waiting.
- **`/cg brainstorm`, then regular.** The goal or the scope is unclear, or several decisions that depend on each other would change what is built. The brainstorm interviews the maintainer and records the decisions with their yes. The build then runs the regular way, as #271's did. Ask before you start it.
- **Full `/cg`.** Only for a dogfood run: the task uses a part of `/cg` that no real task has used yet, and fits in about half a day. Label its issue `cg-run` and tag its ClickUp task `cg-run`, and file what slows the run down as a `dogfood` issue. Ask before you start it.

None of these is a reason for `/cg` by itself: an action that cannot be undone (it waits for the maintainer's yes either way), a large change, or a change to text that decides how agents behave.

## The rest of 2.0: one dispatching session, and the maintainer out of the middle

The maintainer decided on 2026-12-15, after days of accepting every recommendation one at a time: "I don't want to be in the middle anymore." Until 2.0 is released, one session is the dispatching session. For each ready task of 2.0, in the order of the current plan, it dispatches a build agent, then a fresh review agent, has every finding fixed, checks the result itself, and goes on to the next task without asking.

- **A task is accepted when** a fresh review agent leaves no P0 and no P1 open and `v2 checks` is green on the task's last commit. The dispatching session then closes the issue and sets its ClickUp subtask `done`. This replaces the maintainer's acceptance of each task.
- **Decide alone, and write it down.** Each decision goes in the release work report, with a ★ on the ones worth a second thought. The maintainer reads them in one report when 2.0 is ready, and can reverse any of them. An open point takes the least complicated way; `/cg brainstorm` and full `/cg` need the maintainer, so the dispatching session does not start them.
- **Three things still wait for the maintainer:** the name (#254) and the version 1 support end date, asked just before the release; the pilot (#243), which the maintainer runs with real people while the other tasks are built, and whose feedback the release waits for; and each action that cannot be undone, with the release (#255), `main` and tags first.
- **Agents.** One coordinator dispatches a builder and a separate reviewer. Choose Codex or Claude Code and the effort level from the current plan. Prefer a different provider for review when available. If one reaches its limit, save progress and assign independent work to the other. Keep any required provider-specific test or review pending until it can run. Only the coordinator updates shared task records.
- **Two sessions, one file:** when another session may change the same files, work in a clone outside this checkout.
