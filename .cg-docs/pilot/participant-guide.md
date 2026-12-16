# Guide for participants

Thank you for trying Compound GPID. This page says what to do, in order: two to four hours in all, plus the install.

## 1. Install

Follow the one-page start: `docs/v2/start.md` (on GitHub: <https://github.com/GPID-WB/compound-gpid/blob/v2/docs/v2/start.md>). It is written for Stata on Windows. On macOS, or if you write Python, use the install text it links to, `docs/install-block.md`; a developer can pick `--profile developer` there.

Read only that page before you start. Part of what we want to learn is whether one page is enough. Note the time you start and finish, and each step that fails (section 4).

## 2. Before your first task

- Pick a project of your own, in a git repository, with work you would do anyway.
- Work on a copy of it, or on a new git branch (a separate line of changes you can throw away), so that you can drop everything afterwards.
- The first `/cg` proposes a setup and asks for data rules. Give your organization's real classification for each data file, and the highest level your coding agent may read. If it may not read a file, say so: the guide then works without opening it.

## 3. Three tasks

Everyone does task 1. Then an economist does task 2, and the developer does task 3.

**Task 1: a small change (20 to 40 minutes).** Pick one check your code should make and does not. For example, type in the chat:

`/cg check in <your main do-file or script> that the household id is unique and that every weight is present and positive`

The guide decides whether the change needs a short contract (the goal, what is out of scope, the checks) and your yes. Then it makes the change and runs the check.

**Task 2: a planned piece of analysis, in Stata or R (one and a half to three hours).** Pick a result you already produce and add one thing to it, such as a breakdown by region or one more year. Go through the whole loop:

1. `/cg brainstorm <your idea>`. Answer its questions. It writes an intent, a short record of what you want, and asks for your yes.
2. `/cg plan`. Read the plan. It asks what you expect of each number that would surprise you, then for your yes.
3. `/cg work`. It works through the plan without asking again, unless it reaches an action that cannot be undone. Checking agents then review the work.
4. Read the final report. It sets your expectations beside the results. Reply once, to confirm or change its decisions.

**Task 3: a fix with a test, for the developer (one to two hours).** Pick a small bug or a missing function in a package you keep, in R or Python. Use `/cg brainstorm`, `/cg plan` and `/cg work` as in task 2. If the fix taught something worth keeping, type `/cg compound`.

At any time, `/cg status` says where the work stands and what waits on you, `/cg understand` followed by a question explains something in plain words, and `/cg help` names at most three lines to type. None of them changes a file.

## 4. What to note down

- **Time.** When each stage starts and ends: install, setup, each task, and within task 2 or 3 the brainstorm, the plan, the work, the review and your reply.
- **Each problem.** One note per problem, on `friction-template.md`. A problem is anything that failed, confused you, or cost you more than a few minutes.
- **Each stop.** When the guide stops and waits for your reply, write one line after you answer: what did you just approve or change, in your own words?

Never note your data, values, results, outputs or counts drawn from your data, a path that shows your login or your project folder's name, or anyone's name. Write file paths from your project folder down, such as `do/main.do` or `.cg-docs/plans/<file>.md`.

Send your notes to <the maintainer's contact> as you go, or all at once at the end.

## 5. At the end: rank the possible additions

These packs (folders of skills on one subject) could come after 2.0. Name the three you would use most, in order.

| Pack | What it would do |
|---|---|
| writing-wb | write World Bank reports and render documents |
| views | show the project's records as readable web pages, with a dashboard |
| brain | find past solutions in your records without reading them all |
| issues sync | tie GitHub issues to the items of a project roadmap |
| wiki | keep a project wiki |
| audit | measure how much of the agent's attention the skills take up |
| release | write commits, pull requests and release notes |
| maintainer | help other teams write and check their own packs |
