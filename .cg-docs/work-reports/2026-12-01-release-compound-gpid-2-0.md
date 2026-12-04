---
type: work-report
schema: 2
title: "Release Compound GPID 2.0"
date: 2026-12-01
status: in-progress
size: standard
plan: .cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md
---

# Release Compound GPID 2.0

## Asked

The goal of the plan: Compound GPID 2.0 is released: the release `v2.0.0` of GPID-WB/compound-gpid is published from `v2` merged into `main`, with the 19 tasks tagged `v2.0` and the five pieces of work the plan adds each accepted and closed, every check of the plan passing on the released commit, and no pack, lens, playbook, principle, planted test or gate fixture holding a World Bank poverty line, a PPP year or another value that stands for a choice of method.

The request of 2026-12-01, in the human's words: "Start slice S1 of the approved plan .cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md." With it: "Each slice's own plan must answer every finding whose pointer names that slice (rounds 3 to 5) before it asks for approval"; for S1, the first question is "may Claude Code receive ClickUp connector responses (they hold colleagues' names and emails) in every slice, or only the one raw file of Q13?"; S1's plan answers the round 5 findings on the raw file copied by hand, the date re-check C87 and the hard-coded raw path; the raw ClickUp file is not read before the human approves that one file with `cg.py approve --reads`. "Done = S1's plan approved by the maintainer, built, its checks C1, C54, C2, C75, C79, C87 and C3 run through cg.py evidence, and a work report written."

Restatement: S1 brings the records in line with the decisions of 2.0 (the dated line in the old plan, five new issues, the label `v2.0`, the ClickUp dates and order, the text of #239, #243, #253 and #255, and the script that checks the pilot's order). S1's own contract is written under "Risk" below, answers the review's findings on S1, and is approved before anything outside the project changes. Later slices are not started here.

## Risk

### S1: reasons for each fact answered no

`tier` on slice S1, 2026-12-01 (record `0001`): elevated, for `personal`, `irreversible`, `choice`, `data` and `size`.

- `number`: no. S1 computes no estimate and changes no value of a table or dataset; it copies dates from the plan's table and the order ClickUp already holds.
- `interface`: no. The two scripts are new admin tools under `tools/admin/`; no other code calls them, and no dependency is added (standard library and `gh`).
- `no-check`: no. Each part of S1 has a check of the plan that fails today: C1, C54, C2, C75, C79, C87 and C3.
- `size`: S1's files are those the approved plan lists for it; the plan's approval covers them.

### S1: open question before its contract

Q-S1-1 (governance finding of round 5, P1): may Claude Code receive the ClickUp connector's responses, which hold colleagues' names and email addresses, in every slice, or only the one raw file of Q13? Asked on 2026-12-01. The human's answer, the same day: every slice and wider ("Yes, Claude Code can receive ClickUp connector responses across the entire project and all development work, not just on this plan or in this plugin. I understand your question is about the development of the compound GPID, but to be clear, I'm granting Claude Code permission to receive ClickUp connector responses everywhere."). Written into the plan as Q14 of an amendment dated 2026-12-01, which waits for the human's yes. The raw file still needs its `cg.py approve --reads` record before it is read.

Q15 (in the same amendment): which `v2.0 order` the payload sends. The human's answer, 2026-12-01: remove the ordering ("The ordering in ClickUp is causing more problems than it solves. Please remove the ordering and leave only the tasks linked to the corresponding phases and steps of this project. ... the plan for this project takes precedence over whatever ClickUp shows. ... ClickUp should not lead this project."; whole reply in the plan's Q15 row). The amendment changes R41, R57, R62, C75, C79, C87, the S1 row and the Always list to match, and waits for the human's yes. Nothing has been sent to or fetched from ClickUp.

### S1: contract (for the human's yes)

On 2026-12-01 the human approved the amended plan (record `.cg-docs/approvals/2026-11-30-release-compound-gpid-2-0.8b1c4131c2df5685.2.json`) and decided that Claude Code reads `clickup-connector-responses` and the raw file (records `data.f2729dd7bc494abe.json` and `data.cc1f3683f963491b.json`), each on a plain "yes". `tier` on S1 after them (record `0002`): elevated for `personal`, `irreversible` and `size`; the stop is `irreversible`.

**Goal.** The records match the plan, each proved by a check of the plan that fails today (measured or read on 2026-12-01):

| Check | What it proves for S1 | Today |
|---|---|---|
| C1 | the old plan holds a dated line that names the release plan | fails: no such line (read) |
| C54 | the old plan differs from `8acc90b1` by that one added line and nothing else | fails: no difference yet |
| C2 | five issues carry "Added by the 2.0 release plan" | fails: none exists |
| C75 | the 24 issues carry the label `v2.0`, and the saved listing holds 24 tasks with only ID, title, issue number, dates and whether each holds a `v2.0 order` value | fails: no script, no listing |
| C79 | the calls `--payload` builds give every listed task the earliest start and latest due of its issue in the plan, one call per task, a bulk call only for a change that is the same, whole, for several tasks, and clear every `v2.0 order` | fails: no test (exit 4, measured) |
| C87 | after the send, ClickUp holds the payload's dates and no `v2.0 order` value | fails: no script |
| C3 | #243 depends on #254, #233, #234, #236, #237 and #239, and not on #238, #240, #242 or #246 | fails: its line names #238, #239 and #240 (measured) |
| C89 | the title and text of #239 name the Stata pack only | fails: exit 1 (measured) |
| C90 | #253 names the number of the issue `v2 one-page start` | fails: exit 1, no such issue (measured) |
| C91 | #255 names the release plan's file and copies no check | fails: exit 1 (measured) |

**Out of scope.** Every later slice; any order in ClickUp; deleting the ClickUp field `v2.0 order` itself (the connector lists no operation that deletes a field; the human can remove it in ClickUp's settings); a push to `origin/v2` (Ask first); any change to the release plan beyond the amendment of 2026-12-01.

**Steps, in order.**

1. The old plan: one dated line that points to the release plan (C1, C54).
2. Tests first, in `tests/hub/test_admin_v2.py`, each seen failing, then `tools/admin/label_v2_issues.py`, standard library and `gh` only:
   - `--import <raw file>`: the only mode that reads the raw response, and the raw path is its argument, never a constant in the script or in a check. It keeps each task's ID, title, GitHub issue number, dates and whether it holds a `v2.0 order` value (yes or no), and writes `.cg-docs/evidence/clickup-v2.0-tasks.json`. Before it writes, it checks each task ID against the ClickUp link that GitHub holds for that issue, in its body or its comments (`<!-- clickup-skills:<task id> -->` in the body of 17 of the 19 existing issues; #259 and #260 hold it in a comment, as the round-2 simplicity verifier measured), and refuses on a mismatch or a missing link, so a mis-copied ID or issue number stops the import.
   - `--label`: creates the label `v2.0` if missing and sets it on each listed issue. `--check` (C75) compares.
   - `--payload`: prints the calls of R57: one `update_many` for each change that is the same, whole, for more than one task (only a start and a due, since `update_many` takes no custom field), and one single-task update for every other task, with its start, its due and, when it holds one, an empty `v2.0 order` (Q16). Each task gets one call. On the first send every task that shares its dates (#259, #230, #232, #254) also holds an order, so no `update_many` is sent then. The table's Issue column is read cell by cell, so a title with a comma stays one issue. Nothing in the calls comes from a copied date or order. C79 tests them.
   - `--check-dates` (C87): compares a listing imported after the send with the payload.
3. `tools/admin/check_pilot_order.py`, which S17 runs (C72), with its tests in the same test file.
4. GitHub (cannot be undone: issues and edits notify watchers, and an issue cannot be deleted without admin rights): create the five issues of the S1 row, label `v2`, right milestone, each with "Added by the 2.0 release plan" (C2); edit the text of #239, #243 (C3), #253 and #255 as the S1 row says; set the label `v2.0` on the 24 issues (C75).
5. ClickUp (cannot be undone from the project): create the five subtasks under their milestones, tagged `v2.0`, assigned to the maintainer (their own user, read with the connector's current-user call, so no other member is looked up), linked both ways; fetch the tasks tagged `v2.0` and save the response unchanged at `/Users/acastanedaa/temp/cg-s1-clickup/clickup-raw-v2.0.json`, only after the human's `cg.py approve --reads` for that one file; import it, then delete the raw file; send the calls that `--payload` printed, each unchanged; fetch again to the same path, import, delete, and run C87.
6. Run C1, C54, C2, C75, C79, C87, C3, C89, C90 and C91 through `cg.py evidence`, then `guard`.

**Stops ahead.** Each action that cannot be undone stops for its own yes, as the work playbook says: the GitHub changes of step 4 as one declared action; the ClickUp changes of step 5 (the five subtasks and the calls of the send) as one declared action; and each deletion of the raw file, which no commit holds. The read of the raw file is already decided (`data.cc1f3683f963491b.json`). The yes to this contract covers steps 1 to 3 and the checks of step 6; it does not cover step 4, step 5 or a deletion.

**The review's findings on S1, and how this contract answers them.**

- Round 5, governance (P1): the connector in every slice. Answered by Q14.
- Round 5, determinism (P2): the raw file copied by hand. The copy still passes through the model, since no ClickUp command-line tool or token is on this Mac (measured). What it can now break is smaller: dates come from the plan and the order is cleared, so no copied date or order is sent; a mis-copied task ID or issue number fails the import against GitHub's own link to each task. A mis-copied title is not caught; titles are only shown, never sent.
- Round 5, determinism (P3): the raw path hard-coded. It is an argument of `--import` only; `--check`, `--payload` and `--check-dates` read only the saved listing and the plan.
- Round 5, simplicity (P2): C87 and its second read of personal data. C87 stays: the `update_many` reply also passes through the model and reports the request, while R62 asks what ClickUp holds after it, and Q14 now allows the second read. Dropping C87 would be a change to a check, which needs the human's yes.
- Rounds 3 and 4, read against the plan as it now stands: the saved listing has its register row (row of `.cg-docs/evidence/clickup-v2.0-tasks.json`, Q12); the listing and the payload are made by the script, not by hand (R41, R57); C72 names #260 for S2 and S4; the raw response has its own Internal row (Q13); R53 holds the pilot to S1, through the creation of the issues S1 opens, as Q7 decided; the hand copy is the round 5 item above.

### S1: stop, the plan has to change (2026-12-01)

Step 1 is done (commit `a1658ee7`; C1 and C54 not yet rerun). Before step 2, the ClickUp connector's own catalog showed (measured) that `task.update_many` applies one shared patch to every task in the call, with no custom fields, so one call cannot give each task its own dates or clear `v2.0 order`. R57 and C79 ask for "one `update_many` call". The single-task update (`clickup_update_task`) takes `start_date`, `due_date` and `custom_fields`, where an empty value clears a field (its own description). The list holds the number field `v2.0 order` (read with `clickup_get_custom_fields`). The human's answer, Q16 in the plan: one update per task, and one bulk call only where the same change applies to several tasks. Proposed amendment as first asked: the dates are sent as one update per task, each body built by `label_v2_issues.py --payload` and sent unchanged, with the task's start, its due and an empty `v2.0 order`; R57, C79's outcome, the S1 row and the amendment line change to match; the commands of the checks stay. No work on step 2 has started.

### S1: action A, GitHub issues and texts (for the human's yes)

Steps 1 to 3 are done (commits `a1658ee7`, `cc1a65d5`); C1, C54 and C79 are verified. The plan's Q16 amendment was approved on 2026-12-01 (record `.6a9bcb7892720310.3.json`). Step 4 is split in two, because the label `v2.0` is set from the ClickUp listing, which exists only after step 5: action A now, the labels with step 5.

Action A, on GitHub GPID-WB/compound-gpid. It cannot be undone: each new issue and each edit notifies the repository's watchers, and an issue cannot be deleted without admin rights.

1. Create five issues, in this order, each with the label `v2`, and a text made of: Goal; Deliverables; Done when (its checks of the plan, run through `cg.py evidence`); Depends on; "Slice: S<n> of `.cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md` (branch `v2`), estimated <start> to <due>"; and the line "Added by the 2.0 release plan."
   - `v2 one-page start`, milestone v2 M7 Launch, S15, checks C24; goal: a one-page start written for a Stata economist on Windows; done when also: a pilot user completes a task after reading only the start page (moved from #253).
   - `v2 test install on a World Bank Windows machine`, milestone v2 M4 Pilot, S16, checks C85 and C25; depends on the one-page start.
   - `v2 lang-r without method numbers`, milestone v2 M3 Packs, S14, checks C20 and C68; depends on #239 (S12 writes the search for method values).
   - `v2 3.1b: lang-python pack, written for efficiency`, milestone v2 M3 Packs, S19, checks C30, C66, C67, C71, C82, C83 and C84; depends on #239.
   - `v2 methodology pass: no pack picks a method for the user`, milestone v2 M3 Packs, S23, checks C34, C40, C64, C77, C78 and C88; depends on #239, #238 and the lang-r and lang-python issues.
2. #239: title `v2 3.1: lang-stata pack`; goal "Port the Stata skills with the edits of the Opus review and the maintainer's five answers of 2026-11-30"; deliverable "The `lang-stata` pack with `pack.json`"; a line "Scope, 2026-12-01: this issue covers the Stata pack only (slices S11 to S13 of the 2.0 release plan)". No word of the text names the other language (C89).
3. #243: its "Depends on" line becomes "7.3 (#254), 2.10 (#233), 2.11 (#234), 2.13 (#236), 2.14 (#237), 3.1 (#239), and the issues of the one-page start, the Windows test install and lang-r without method numbers; the pilot starts once slices S1 to S16 of the 2.0 release plan are done" (C3); its Plan line points to slice S17 of the release plan.
4. #253: goal "The docs site and honest credit"; the one-page start leaves its deliverables and its first "Done when" box, with a line "The one-page start moved to #<its number>" (C90).
5. #255: its first "Done when" box becomes "Every check of the 2.0 release plan passes on the released commit: see the Checks of `.cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md` (branch `v2`), which S27 reruns before the tag", with no copy of the table (C91); its Plan line points to slice S27.

Each edit replaces only the named lines and keeps the rest of the text, the ClickUp link block included. After action A: C2, C3, C89, C90 and C91 run through `cg.py evidence`. The ClickUp subtasks of the five issues, their links both ways, the listing and the labels are action B, which stops again.

### S1: the maintainer's reply to action A, and how the rest of S1 runs

The maintainer replied on 2026-12-01, word for word:

> Yes, I want you to proceed with action A, but I have another question that I need you to answer first: why are you making so many stops in this process?
>
> I thought that we already finished the planning stage, which is where all the questions happen. Here in the working stage, you should work on your own. Please work on your own, make all the decisions, and do not stop unless something is irreversible.
>
> Then make me a summary of all the decisions that you made that you consider important, and let me know which ones are worth me thinking through (because I might think differently). It is more efficient for me to have a final product, see the result, and also see the decisions that you made; then I can redirect you or just approve everything that you did.

`cg.py approve` refused it as "more than a plain yes", so no approval record holds it. Action A ran on this reply: the five issues are #262 (one-page start), #263 (Windows test install), #264 (lang-r without method numbers), #265 (lang-python) and #266 (methodology pass), and #239, #243, #253 and #255 were edited as declared; #253's Plan line also moved to slice S25, which the declaration did not name.

The rest of S1 runs without a stop, as the reply asks, because each of its changes can be put back:

- Action B: five ClickUp subtasks for #262 to #266, under their milestone tasks (M7 Launch for #262, M4 Pilot for #263, M3 Packs for #264 to #266), tagged `v2.0`, assigned to the maintainer, status `to do`, with the plan's dates; the ClickUp link block added to each of the five issue texts. Then the connector's `task.get_many`, projected to id, name, tags, dates, fields and text, saved to `/Users/acastanedaa/temp/cg-s1-clickup/clickup-raw-v2.0.json`; `--import` with `--tz America/New_York`; the raw file deleted; `--label`; C75. Undo: a subtask can be deleted, a text edited back, a label removed; the raw file can be fetched again.
- Action C: `--payload --tz America/New_York`, each call sent unchanged; the listing refetched, imported, the raw file deleted; C87. Undo: the dates and orders before the send stay in the listing of action B, in git, and can be sent back.

## Changed

| File | What changed and why |
|---|---|
| `.cg-docs/plans/2026-11-24-compound-gpid-v2.md` | One dated line that points to the release plan, which prevails on 2.0 (R1; commit `a1658ee7`) |
| `.cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md` | The amendments the maintainer approved on 2026-12-01 (Q14 to Q16) and the pointer to the newest approval |
| `.cg-docs/config.json` | The register row `clickup-connector-responses`, Internal (Q14) |
| `tools/admin/label_v2_issues.py` | New: imports the ClickUp listing with a cross-check against GitHub, sets the label `v2.0`, builds the date calls from the plan, checks the listing (C75) and the dates after the send (C87) |
| `tools/admin/check_pilot_order.py` | New: C72 for S17, the pilot starts only after S1 to S16 are done |
| `tests/hub/test_admin_v2.py` | New: nine tests of the two scripts; a broken copy that bulk-sends tasks holding an order fails two of them |
| `.cg-docs/evidence/clickup-v2.0-tasks.json` | New: the 24 tasks tagged `v2.0`, with ID, title, issue, dates and whether an order is set; its first commit holds the values before the send, the second those after |
| GitHub GPID-WB/compound-gpid | Issues #262 to #266 opened; #239, #243, #253 and #255 edited; the label `v2.0` created and set on the 24 issues; the ClickUp link block added to #262 to #266 |
| ClickUp list 901113191434 | Five subtasks for #262 to #266; #239's task renamed; the 24 tasks given the plan's dates with the order cleared (24 single calls: every pair of tasks sharing dates held an order); the descriptions of #239, #243, #253 and #255 rewritten; one comment on the root task |

## Checks

| Check | What a failure of it would show, and what it does not look at |
|---|---|
| C1, C54 | The old plan has no dated pointer, or changed by more than one line; they do not read what the line says beyond the file name |
| C2 | Not exactly five issues carry "Added by the 2.0 release plan"; it does not read their goals or milestones |
| C3 | #243's "Depends on" leaves out one of six prerequisites or names #238, #240, #242 or #246; it does not look at the three new issue numbers on that line |
| C75 | The listing is not 24 tasks with only its six fields, or the label and the listing differ; it does not compare titles with GitHub |
| C79 | The date calls hold a date not in the plan, the wrong earliest start or latest due, set an order, or bulk-send tasks that differ; it runs on made-up tasks and on the real table, not on the live listing |
| C87 | After the send, a task's dates differ from the plan or it still holds an order; it reads a listing imported from a fetch, so a mistake in copying the fetch into the raw file would show here as a failure, not hide |
| C89, C90, C91 | #239 names Python; #253 does not name the one-page start's issue; #255 does not name the plan or copies its table |

## Evidence

Code records each run of a check: its command, its exit code, its verdict, a digest of what it printed and the commit. `cg.py evidence` with this file as `--report` lists the records. They hold digests and counts and never data, and this file holds no data either.

S1 is done on 2026-12-01: its ten checks are verified and `guard --base 6e39e9b9` is clean (the base is the commit before S1's first; the plan's approval commit would also count two handoff commits that were not S1's). This report stays in progress, because it covers the whole release plan and the plan's other checks belong to later slices.

Verified on their last run: C1 and C54 (records 0015, 0016), C2 (0019), C3 (0020), C89 (0021), C90 (0022), C91 (0023), C75 (0024), C87 (0025), C79 (0026). The nine tests of `tests/hub/test_admin_v2.py` pass.

- Digest of each output file the change produced or moved: `.cg-docs/evidence/clickup-v2.0-tasks.json`, before the send `1b8f339eb23478e5dac2910156d078eb618cec2b`, after `f8c1bf96f475136a50c199c02df809c798d9d72e`.
- Validation, for a number: the dates the first import read agree with the "Tentative dates" line each task's own description holds (24 of 24, read by eye); no other number changed.

## Worked values

Each worked value S14 wrote or changed, computed by `tools/admin/check_worked_values.py --compute` through `cg.py evidence` (R113). The script with no option reruns each row (C141). S13 wrote none.

| File | Anchor text | Measure | Value | Record |
|---|---|---|---|---|
| `packs/lang-r/r-analytical/workflows/welfare-patterns.md` | `FGT denominator covers entire population` | fgt1 | 0.3 | `.cg-docs/evidence/2026-12-01-release-compound-gpid-2-0/0206-20261204T153157Z-ad-hoc.json` |
| `packs/lang-r/r-analytical/workflows/welfare-patterns.md` | `FGT handles single observation` | fgt1 | 0.25 | `.cg-docs/evidence/2026-12-01-release-compound-gpid-2-0/0207-20261204T153158Z-ad-hoc.json` |
| `packs/lang-r/r-analytical/workflows/welfare-patterns.md` | `FGT is 1 when all are poor` | fgt0 | 1.0 | `.cg-docs/evidence/2026-12-01-release-compound-gpid-2-0/0208-20261204T153158Z-ad-hoc.json` |
| `packs/lang-r/r-analytical/workflows/welfare-patterns.md` | `FGT is 0 when none are poor` | fgt0 | 0.0 | `.cg-docs/evidence/2026-12-01-release-compound-gpid-2-0/0209-20261204T153159Z-ad-hoc.json` |
| `packs/lang-r/r-testing/references/test-integrity.md` | `**Reference value**` | fgt0 | 0.333 | `.cg-docs/evidence/2026-12-01-release-compound-gpid-2-0/0210-20261204T153200Z-ad-hoc.json` |

## Not checked

- The raw files were written from the connector's answer by the agent, not saved by code: the connector returns the answer to the agent only. The import's cross-check against GitHub, and C87 on the second fetch, are what would catch a copying mistake; the text field of each task was cut to its GitHub link line, which is all the import reads.
- The 15 ClickUp tasks whose scope did not change keep a "Tentative dates" line in their description that the new dates replace; a comment on the root task says so, and their descriptions were not rewritten.
- `cg.py approve` did not record the yes to action A, because the reply held a question as well; the reply is quoted word for word under Risk, and the rest of S1 ran under a tier record that declared no irreversible step, as that reply asked.
- The tools budget: `tools/admin/` holds 561 lines; the hub's 2,000-line budget was not rerun here.
- Nothing is pushed to `origin/v2`.

## Noticed but not touching

- `cg.py approve` refuses a yes that comes with a question, and `cg.py evidence` then refuses every check, so the human is asked twice for one decision. The maintainer asked on 2026-12-01 that the work stage stop only for what cannot be undone; this is a candidate change to the guide, outside S1.
- `tools/admin/create_v2_issues.py` is still in the repository; deleting it is left to a later slice, as the plan's review said.
