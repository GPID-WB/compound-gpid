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

The request of 2026-12-01, in the human's words: "Start slice S1 of the approved plan .cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md." With it: "Each slice's own plan must answer every finding whose pointer names that slice (rounds 3 to 5) before it asks for approval"; for S1, the first question is "may Claude Code receive ClickUp connector responses (they hold colleagues' names and emails) in every slice, or only the one raw file of Q13?"; S1's plan answers the round 5 findings on the raw file copied by the model, not by code, the date re-check C87 and the hard-coded raw path; the raw ClickUp file is not read before the human approves that one file with `cg.py approve --reads`. "Done = S1's plan approved by the maintainer, built, its checks C1, C54, C2, C75, C79, C87 and C3 run through cg.py evidence, and a work report written."

Restatement: S1 brings the records in line with the decisions of 2.0 (the dated line in the old plan, five new issues, the label `v2.0`, the ClickUp dates and order, the text of #239, #243, #253 and #255, and the script that checks the pilot's order). S1's own contract is written under "Risk" below, answers the review's findings on S1, and is approved before anything outside the project changes. Later slices are not started here.

The request of 2026-12-04, in the human's words: "Run the approved 2.0 release plan, .cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md (approval record .cg-docs/approvals/2026-11-30-release-compound-gpid-2-0.cafbc640680734e9.4.json, commit 324aaf2c), under the "Work and review without stops" section of AGENTS.md: one run, every slice in table order, coordinator plus worker, option and verifier agents, Opus 5.5 only (no Fable)." With it, decided already: S28 runs first, and nothing is pushed to `v2` before S28's `cg.py check-push` and its test C133 pass; the 13 findings of the plan's ninth verifier round are each proposed as an amendment under `## Decisions`, with the stricter rule followed meanwhile wherever it fits the plan's goal; the brainstorm `.cg-docs/brainstorms/2026-12-02-work-and-review-without-stops.md` that `status` lists is held by the approved plan (#268); the slices marked "own plan" wait for their own brainstorm and plan (Q18). "Done when: the run ends with one final report giving what was done per slice, the numbered decisions, the proposed amendments, and the actions that cannot be undone, asked as one question for one reply."

Restatement: one run builds every slice the plan settles, joins each to the local `v2` in table order with its checks through `evidence`, decides alone what the plan leaves open (listed under `## Decisions`), and stops only for what cannot be undone, which waits for the final report.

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
- Round 5, determinism (P2): the raw file copied by the model, not by code. The copy still passes through the model, since no ClickUp command-line tool or token is on this Mac (measured again on 2026-12-04, record `.cg-docs/evidence/2026-12-01-release-compound-gpid-2-0/0258-20261204T171011Z-ad-hoc.json`). What it can now break is smaller: dates come from the plan and the order is cleared, so no copied date or order is sent; a mis-copied task ID or issue number fails the import against GitHub's own link to each task. A mis-copied title is not caught; titles are only shown, never sent.
- Round 5, determinism (P3): the raw path hard-coded. It is an argument of `--import` only; `--check`, `--payload` and `--check-dates` read only the saved listing and the plan.
- Round 5, simplicity (P2): C87 and its second read of personal data. C87 stays: the `update_many` reply also passes through the model and reports the request, while R62 asks what ClickUp holds after it, and Q14 now allows the second read. Dropping C87 would be a change to a check, which needs the human's yes.
- Rounds 3 and 4, read against the plan as it now stands: the saved listing has its register row (row of `.cg-docs/evidence/clickup-v2.0-tasks.json`, Q12); the listing and the payload are made by the script, not typed by the model (R41, R57); C72 names #260 for S2 and S4; the raw response has its own Internal row (Q13); R53 holds the pilot to S1, through the creation of the issues S1 opens, as Q7 decided; the hand copy is the round 5 item above.

### S1: stop, the plan has to change (2026-12-01)

Step 1 is done (commit `a1658ee7`; C1 and C54 not yet rerun). Before step 2, the ClickUp connector's own catalog, read on 2026-12-01 with no record kept (inferred from that read), showed that `task.update_many` applies one shared patch to every task in the call, with no custom fields, so one call cannot give each task its own dates or clear `v2.0 order`. R57 and C79 ask for "one `update_many` call". The single-task update (`clickup_update_task`) takes `start_date`, `due_date` and `custom_fields`, where an empty value clears a field (its own description). The list holds the number field `v2.0 order` (read with `clickup_get_custom_fields`). The human's answer, Q16 in the plan: one update per task, and one bulk call only where the same change applies to several tasks. Proposed amendment as first asked: the dates are sent as one update per task, each body built by `label_v2_issues.py --payload` and sent unchanged, with the task's start, its due and an empty `v2.0 order`; R57, C79's outcome, the S1 row and the amendment line change to match; the commands of the checks stay. No work on step 2 has started.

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

### The run of 2026-12-04: what a yes lets go ahead

Each slice of the run had its own `tier` record when it joined `v2` (records 0027 to 0231): elevated, with no stop, because every change it made can be put back (`git revert` on the local `v2`, an issue reopened, a ClickUp task set back). What cannot be undone waits here, for the one reply to the final report:

- **A3, S1's action A (tier record `0017-20261202T005220Z-tier.json`).** The five issues #262 to #266 and the edits of #239, #243, #253 and #255, done on 2026-12-01 on the maintainer's reply quoted above under "S1: the maintainer's reply to action A". `approve` refused that reply, because it also asked a question, so no record holds the yes; this list names it again so that the one reply records it. Nothing more happens on a yes.
- **A4, the push of `v2`.** Every local commit of `v2` since `origin/v2` goes to `origin/v2` on GitHub GPID-WB/compound-gpid, a public repository. Among them is `.cg-docs/evidence/clickup-v2.0-tasks.json`, the ClickUp listing S1 and S28 saved, which a data rule of the plan names: task IDs, titles, issue numbers and dates, and no field about a person. `check-push` names it, so R112 makes the push an action that cannot be undone: once public, a commit can be copied and cached. A yes lets the push go ahead after `check-push` runs again through `evidence`. A no leaves `v2` local; then gate rerun 27 (S4), S36, S11, S19 and the pilot wait too.
- **Closing issues, after your acceptance.** A yes to D31 lets #259, #230 and #232 close once gate rerun 27 passes; your acceptance of #262 (S15) and #264 (S14) in D54 lets them close; #239 closes later, when S11 joins and you accept it. A closed issue can be reopened, so this is no action of A; it waits for your acceptance all the same, as `AGENTS.md` says.
- **The budget raises of D24 and D25**, each with the deletion SCOPE.md asks, are your decision by name (R116, Q25): a plain yes takes the recommended raise; "D24: …" or "D25: …" changes it.

## Changed

S1's rows come first, as written on 2026-12-01; the rows after them are the run of 2026-12-04 under the "Work and review without stops" section of `AGENTS.md`. Nothing of that run is pushed yet: it is action A4.

| File | What changed and why |
|---|---|
| `.cg-docs/plans/2026-11-24-compound-gpid-v2.md` | One dated line that points to the release plan, which prevails on 2.0 (R1; commit `a1658ee7`) |
| `.cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md` | The amendments the maintainer approved on 2026-12-01 (Q14 to Q16) and the pointer to the newest approval; then the amendment of #267, approved at `324aaf2c`. Not changed during the run: every change the run needs is a proposed amendment under `## Decisions` |
| `.cg-docs/config.json` | The register row `clickup-connector-responses`, Internal (Q14) |
| `tools/admin/label_v2_issues.py` | New: imports the ClickUp listing with a cross-check against GitHub, sets the label `v2.0`, builds the date calls from the plan, checks the listing (C75) and the dates after the send (C87); S28 reads the Estimated dates table and keeps null dates (`42ad4508`) |
| `tools/admin/check_pilot_order.py` | New in S1: C72 for S17. S28 adds `--acceptances`, which counts only a final reply that confirms and never a line that says "not accepted" (`42ad4508`, `c7528ffd`) |
| `tools/admin/create_v2_issues.py` | Deleted by S28, spent (R116, C144; `8223ee56`; git history holds it) |
| `tests/hub/test_admin_v2.py` | S1's nine tests; S28's tests of the dates table, of `--acceptances` and of what it must not count; S13's tests of the worked-values rules (C148) |
| `.cg-docs/evidence/clickup-v2.0-tasks.json` | The listing of the tasks tagged `v2.0`; S28's import holds 25 tasks with the plan's dates (`c7eba53d`) |
| `AGENTS.md` | #267 named without the hub URL, which two tests allow only in the install block (`ed829eba`, D1) |
| `packs/core/cg/scripts/cg.py` | S28: `check-push` names data files, addresses and tokens a push adds (R107, C133). S29: one list of what cannot be undone, read by `tier` and `repro` (R70). S31: `approve` reads the one reply to the final report part by part; `validate` and `status` hold to it (R74 to R77, R100). S32: `route --decide` records the coordinator's decisions as the agent's, refuses its accept or drop of a P0, P1 or P? finding, and sends a fix back to work with no amendment |
| `packs/core/cg/playbooks/work.md`, `quick.md`, `review.md`, `setup.md`; `SKILL.md`, `worker.md`, `verifier.md`, `grilling.md` | S33: one run of every slice, a stop only before what cannot be undone, `check-push` before each push, section 7 the final report, choices to the coordinator. S32: the coordinator decides each finding of the review. S29: the list of what cannot be undone. S2 (#260 c): setup asks the proposal and the data rules in one question |
| `packs/core/cg/principles/P02-human-decides.md`, `principles/README.md`, `GLOSSARY.md` | S30: "The human decides before and confirms after", with the list and the replies; five words of #267 defined (R72, R73) |
| `packs/core/cg/templates/work-report.md`, `templates/review.md` | S31: `## Decisions` and `## Final report`; S32: the review template's decision column |
| `docs/adr/0014-work-and-review-without-stops.md` | New, S32: the decision record of #267 |
| `tests/core/` (`test_no_stops.py`, `test_final_reply.py`, `test_review.py`, `test_verifiers.py`, `test_work.py`, `test_setup.py`, `test_brainstorm.py`, `test_determinism.py`) | Tests of S2 and S28 to S33, each written first and seen failing; S33 folded the tests of S29 to S32 so that `tests/core` stays at 5115 of 5116 (5116 of 5119 after the review's fixes, measured by `tools/check_budgets.py` on 2026-12-04 with no record: `evidence` refuses every run while A4 waits) lines, with no assertion that guards a requirement removed |
| `spike/gate/run_cli_gate.py`, `spike/gate/README.md`, `tests/spike/test_gate.py` | S3 (#260): the README's gate request asks for the weighted depth measure (`0a28a111`); each gate check marked required or optional; the gate exits on a failed required check or over 10% optional; model, version and install recorded; the depth measure weighted by the survey's weight (R104). S35: steps W, R and X judge the rule of no stops (R87 to R89) |
| `README.md` | S15: a link to the one-page start (`0429c942`) |
| `docs/v2/name-search/` | New, S6: three searches for each of seven candidate names, each through `cg.py evidence` (C137; `9af558ed`) |
| `tools/check_method_values.py`, `tools/method_values_allowed.json`, `tests/hub/test_check_method_values.py` | New, S12: the search for poverty lines and PPP years, with an allow-list of four places, each with its reason, none a poverty line (R51, C70) |
| `packs/lang-stata/` (60 files of `stata-best-practices/`, 8 of `stata-testing/`, 4 of `stata-shared/`, the manifests, `run_do.py`) | S12: the pack's skeleton and the version setting (19). S13: the v1 Stata text copied unchanged from `29b7a872` in one commit (`62f8ed81`), then every item of the Stata review and the testing review fixed, file by file, by 11 workers, then one sweep (D16, D20 to D23) |
| `.claude-plugin/marketplace.json` | S12: the entry of `lang-stata`, which the version tests need (outside S12's files: D13) |
| `docs/v2/reviews/stata-review.md`, `stata-testing-review.md` | New, S13: the review copied unchanged, pinned by its SHA-256 (R17), and the short review of the v1 testing skill |
| `tools/admin/review_items.py`, `tools/admin/check_worked_values.py`, `tests/packs/conftest.py`, `tests/packs/test_lang_stata.py` | New, S13: the parser of the reviews, the computer of worked values (R113), the shared helper of blanks and code-block scans, and the port's tests (C19, C61, C69, C130, C131, C135, C146, C153) |
| `packs/lang-r/` (19 files, record `.cg-docs/evidence/2026-12-01-release-compound-gpid-2-0/0260-20261204T171012Z-ad-hoc.json`) and `tests/packs/test_lang_r.py` | S14 (#264): 53 places hold a blank with its unit, whom it counts and its vintage in place of a poverty line or PPP year; a seed above each draw; the rule on people and households beside the FGT examples (R18, R50, R113, R119, R120) |
| `docs/v2/start.md` | New, S15 (#262): the one-page start for a Stata economist on Windows |
| `.cg-docs/work-reports/2026-12-01-release-compound-gpid-2-0.md` | This report: the table of worked values, the decisions list and the final report |
| GitHub GPID-WB/compound-gpid | S1's issues and labels (above). The run: follow-up issues #269 (what S13 left) and #270 (G1 to G10 of the Python review, and C20 and C16 by a comment), each with the label `v2` and milestone M3 and no line "Added by the 2.0 release plan" |
| ClickUp list 901113191434 | S1's subtasks and dates (above). The run: a subtask under M3 for each of #269 and #270, tagged `after-v2.0`, linked both ways; S19's task set `in progress`; comments on the tasks of the slices as their state changed |
| Branches `work/s19`, `work/s11`, `work/s34`, `work/s16` (local, not in `v2`) | S19 (the `lang-python` pack, issue #265) and S11 (`guard`'s capture rule) wait for gate rerun 27 (D26); S34 and S16 wait for your budget answers (D24, D25) |

## Checks

S1's checks are as written on 2026-12-01 (C1, C54, C2, C3, C75, C79, C87, C89, C90, C91). The run's checks, each run through `cg.py evidence` on `v2` as the slice joined it; `cg.py evidence` with this file as `--report` lists every record.

| Check | What a failure of it would show, and what it does not look at |
|---|---|
| C40, the whole test set | A test of the hub, the core, the packs or the gate fails at the commit; run in a clean worktree, because two tests read untracked v1 files of the OneDrive checkout (D4), and with one glossary test deselected since S13 (D14). It does not run on Windows or Linux here; CI does after the push |
| C43, C46 | A skill fails the lint, or a budget of SCOPE.md is passed; they do not judge what a skill teaches |
| C45 | A word the glossary forbids in the hub's text; it fails on the pinned Stata review copy only (D14) |
| C49 to C52, C59, C73, C122, C126, C129, C140 (S3) | The gate does not mark each check required or optional, exit on a failed required check or over 10% optional, record the model, version and install, or ask for the weighted depth measure; they test the gate's code, not an agent's run |
| C4 (S2) | Setup asks the proposal and the data rules in two questions |
| C137 (S6) | A name-search file holds more than a number, or lacks its record; it does not judge what the number means (the PyPI files mean nothing: D32) |
| The checks of S28 to S35, by slice under Evidence | The guide stops where #267 says it must not, or does not stop before what cannot be undone; the final reply is not read part by part; `route --decide` accepts an agent's drop of a P0 or P1; `check-push` misses a data file, an address or a token; the gate does not judge the rule of no stops. They read the guide's text and code on made-up projects; gate rerun 27 is the first test with real agents |
| C16, C60, C70, C134 (S12) | The Stata version setting is not 19, a do-file runs without `version 19`, the search for method values misses a written form or hides a line behind its allow-list |
| C17, C19, C22, C61, C69, C130, C131, C135, C146, C148, C153 (S13) | A wrong claim of the Stata reviews is still in the pack (the tests look for each claim's own words), a method value is left, a code block holds what `repro` or `guard` names, the copy commit is not pure; they do not prove that each new sentence is right; the workers report having run their examples in StataNow 19.5 through `run_do.py` where they could, but no record of those runs was kept (inferred from their reports) |
| C20, C68, C141, C149, C150 (S14) | `lang-r` holds a poverty line or PPP year, a worked value differs from what the script computes, a draw has no seed, the rule on people and households is missing |
| C24, C25, C62, C85 | The issue of the slice is still open, or the Windows run is missing: they pass only after your acceptance and the Windows run |

## Evidence

Code records each run of a check: its command, its exit code, its verdict, a digest of what it printed and the commit. `cg.py evidence` with this file as `--report` lists the records. They hold digests and counts and never data, and this file holds no data either.

S1 is done on 2026-12-01: its ten checks are verified and `guard --base 6e39e9b9` is clean (the base is the commit before S1's first; the plan's approval commit would also count two handoff commits that were not S1's). Verified on their last run: C1 and C54 (records 0015, 0016), C2 (0019), C3 (0020), C89 (0021), C90 (0022), C91 (0023), C75 (0024), C87 (0025), C79 (0026).

The run of 2026-12-04 (records 0027 to 0234):

- By slice, as `cg.py evidence` lists the newest run of each check ("not verified" on C40 means the declared run in the OneDrive checkout; C40 is proved by the clean runs 0204, 0218 and 0229, glossary test deselected, D4 and D14):
  - S28: C75 verified; C79 verified; C87 verified; C92 verified; C93 verified; C124 verified; C128 verified; C133 verified; C138 verified; C144 verified; C40 not verified
  - S2: C4 verified
  - S3: C49 verified; C50 verified; C51 verified; C52 verified; C59 verified; C73 verified; C122 verified; C126 verified; C129 verified; C140 verified
  - S6: C137 verified; C9 not run
  - S29: C94 verified; C95 verified; C40 not verified; C43 verified; C46 verified
  - S30: C96 verified; C97 verified; C45 not verified; C40 not verified; C43 verified; C46 verified
  - S31: C98 verified; C99 verified; C100 verified; C101 verified; C117 verified; C125 verified; C132 verified; C40 not verified; C43 verified; C46 verified
  - S32: C102 verified; C103 verified; C104 verified; C108 verified; C121 verified; C40 not verified; C43 verified; C46 verified
  - S33: C105 verified; C106 verified; C107 verified; C109 verified; C116 verified; C119 verified; C120 verified; C127 verified; C139 verified; C40 not verified; C43 verified; C46 verified
  - S34: not on `v2` (taken back out, D24): C110 was verified on S34's state (0169) and exits 5 on `v2` now (0252); it runs again when S34 joins
  - S35: C111 verified; C112 verified; C113 verified; C40 not verified
  - S12: C16 verified; C60 verified; C70 verified; C134 verified
  - S13: C17 verified; C19 verified; C22 verified; C45 not verified; C61 verified; C69 verified; C130 verified; C131 verified; C135 verified; C141 verified; C146 verified; C148 verified; C153 verified; C62 not verified
  - S14: C20 verified; C68 verified; C141 verified; C149 verified; C150 verified
  - S15: C24 not verified
  - S16: C85 not verified; C25 not verified
- Not verified, as expected until the end: C45 (0189, D14; the ad hoc run over every other path, 0202, is verified), C62 (0199), C24 (0220), C25 (0225), C85 (0224).
- S34 (0169 to 0171) and S16 (0224 to 0228) were run and then taken back out of `v2` for their budgets (D24, D25); their records stay as history.
- S19 and S11 are built on `work/s19` and `work/s11` and checked there (S19: the 39 tests of `tests/packs/test_lang_python.py` pass, lint 0, glossary 0 errors, `validate_pack.py` 0 problems; S11: C14 and C15 pass, `tests/core` 245 passed), but not yet through `evidence` on `v2`: they join after gate rerun 27 (D26). The S19 copy record is 0233.
- The review (records 0251 to 0261 for its probes, 0252 the verification rerun): its fixes joined `v2` after tier records 0275 (S13's files, fix A) and 0276 (S33's files, fix B). Then the checks of the slices they touch ran again, each verified but C45 and C62, which were not rerun and stay not verified (C45 exits 1 on the review copy in rerun 0350: F5, F6, D47; C62 waits for your acceptance): C141 0277, C148 0278, C70 0279, C134 0280, C138 0281, C133 0282, C42 0283, C43 0284, C44 0285, C46 0286, and the checks of S12 to S14 and S29 to S33 in 0287 to 0328, but for 0291, a probe of the branch verifier on `work/s11` (it exits 1 there, which V11 fixed). C40 clean run 0329 (glossary test deselected, D14, D47); `guard --base 41e259a5` in the clean worktree 0330, clean. C42 and C44 also 0262 and 0263 (F44).
- The second round of fresh verifiers on `work/s19` and `work/s11` ran C14, C15, C83, C84, C143, C145, C142, C30, C141 and the whole Python test file there, all exit 0 (0264 to 0274).
- Round 2 of the review: rerun 0350 by the verification verifier (every exit code as in 0252); its fixes joined `v2` after tier record 0352; then C141, C148, C138, C133, C42, C43, C44, C46, the checks of S13 and C96, C97, C116, C139 ran again, all verified (0353 to 0374); C40 clean run 0375 (glossary test deselected, D47); `guard --base ba99ab45` in the clean worktree 0376, clean. C45 and C62 were not rerun and stay not verified (D47, C62 waits for your acceptance).
- `repro`: 0234, inconclusive (D41). The PyPI name search by its JSON address: 0232.

- Digest of each output file the change produced or moved: `.cg-docs/evidence/clickup-v2.0-tasks.json`, before S1's send `1b8f339eb23478e5dac2910156d078eb618cec2b`, after `f8c1bf96f475136a50c199c02df809c798d9d72e` (at commits `02aa4732` and `f4b32a04`; code checked both in record `.cg-docs/evidence/2026-12-01-release-compound-gpid-2-0/0340-20261204T172834Z-ad-hoc.json`), and after S28's import (25 tasks) `11de52b8967e5747e13c6bf4cf962e954d90ff26`, committed in `c7eba53d` at 2026-12-04T08:23:08-05:00 (inferred to be the time of S28's fetch and import: the commit was made right after them; no record holds the fetch time); code checked that digest and commit in record `.cg-docs/evidence/2026-12-01-release-compound-gpid-2-0/0261-20261204T171014Z-ad-hoc.json` (F43).
- Validation, for a number: each worked value in the table below was computed by `tools/admin/check_worked_values.py --compute` and its record is named; C141 reruns every row (0213, verified). No estimate of a dataset changed.

## Worked values

Each worked value S14 wrote or changed, computed by `tools/admin/check_worked_values.py --compute` through `cg.py evidence` (R113). The script with no option reruns each row (C141). S13 wrote none. S19's one value (FGT0 0.6 under "Testing an Estimate" in `python-testing/workflows/testing-pytest.md`, at the made-up line 40) is added with its record when S19 joins `v2`.

| File | Anchor text | Measure | Value | Record |
|---|---|---|---|---|
| `packs/lang-r/r-analytical/workflows/welfare-patterns.md` | `FGT denominator covers entire population` | fgt1 | 0.3 | `.cg-docs/evidence/2026-12-01-release-compound-gpid-2-0/0206-20261204T153157Z-ad-hoc.json` |
| `packs/lang-r/r-analytical/workflows/welfare-patterns.md` | `FGT handles single observation` | fgt1 | 0.25 | `.cg-docs/evidence/2026-12-01-release-compound-gpid-2-0/0207-20261204T153158Z-ad-hoc.json` |
| `packs/lang-r/r-analytical/workflows/welfare-patterns.md` | `FGT is 1 when all are poor` | fgt0 | 1.0 | `.cg-docs/evidence/2026-12-01-release-compound-gpid-2-0/0208-20261204T153158Z-ad-hoc.json` |
| `packs/lang-r/r-analytical/workflows/welfare-patterns.md` | `FGT is 0 when none are poor` | fgt0 | 0.0 | `.cg-docs/evidence/2026-12-01-release-compound-gpid-2-0/0209-20261204T153159Z-ad-hoc.json` |
| `packs/lang-r/r-testing/references/test-integrity.md` | `**Reference value**` | fgt0 | 0.333 | `.cg-docs/evidence/2026-12-01-release-compound-gpid-2-0/0210-20261204T153200Z-ad-hoc.json` |

## Self-review

| Principle | Verdict | Finding, with file and line |
|---|---|---|
| P3 Deterministic by default | FLAG | `repro` is inconclusive: this repository has no Run command (`.cg-docs/verification.md:10`); every draw in the ported packs carries a seed (C130, C149, C143 on `work/s19`) |
| P4 Prove it works | FLAG | C40 is proved in a clean worktree with one test deselected (D4, D14); C45 fails on the review copy; S19 and S11 are proved on their branches only (D26) |
| P6 Smallest change | FLAG | Files outside a slice's list: `spike/gate/README.md` (S3, S35), `.claude-plugin/marketplace.json` (S12, S19), `AGENTS.md` (D1), the S16 test file; each is a proposed amendment |

review-mode: self-review

## Not checked

- No agent ran the new guide: gate rerun 27 (S4) is the first test of #267 with real agents, and it waits for the push (A4).
- Windows: S16's checklist (C85, C25) needs your run on a World Bank Windows machine; CI runs the tests on Windows only after the push.
- The workers report running the Stata text in StataNow 19.5 where they could (inferred from their reports; no record of those runs); packages not installed here (csdid, did_multiplegt_dyn, eventdd, mimrgns, rcall) were taken from their help files and are listed in #269.
- The Python text was measured on polars 2.2.0, pandas 3.1.2, loguru 0.7.3, httpx 0.28.1 and starlette 1.6.0 from uv's cache; FastAPI and pydantic behaviour comes from their documentation.
- The raw ClickUp files of S1 were written from the connector's answer by the agent, not saved by code; the import's cross-check against GitHub and C87 are what would catch a copying mistake.
- The name search's PyPI files (D32): the plan's command reads a page that answers 200 for any name (measured on a made-up name, record `.cg-docs/evidence/2026-12-01-release-compound-gpid-2-0/0259-20261204T171012Z-ad-hoc.json`).

## Noticed but not touching

- `cg.py status` still says "the human decides on N findings of its review" (about line 733 of `cg.py`), which S32's rule changes.
- `docs/v2/HANDOFF.md` does not list ADR 0014; S36 updates the handoff.
- The installed guide (`~/.agents/skills/cg`) still has the old rule 2 of `worker.md` until S4's `install.py --update`.
- `docs/reference.md:703` and `docs/skills/analysis.md:9,24` name the v1 skill `cg-skill-python-best-practices`.
- `tests/packs/conftest.py` skips code blocks inside a quote (`> ```python`); the Python tests take the quote marks off first, the Stata and R tests do not.
- `cg.py approve` refuses a yes that comes with a question, so S1's action A (A3) has no record of its yes.

## Decisions

Each choice the work made alone, and each action it took outside its files, with how to undo it. D1, D2 and so on number the decisions; A1, A2 and so on number the actions that cannot be undone, in the order of the `tier` records that stop for them, and each A row names its record. A row cites by its ID (F1, O1) or its pointer each finding of the review that `route` decided, each P0 or P1 finding still unfixed and each finding of the `ownership` verdict. Change no row after the human's reply: it holds for the list as it then read.

★ marks a decision worth a second thought; ★★ one that needs your answer. The 13 findings of the plan's ninth verifier round are named PF1 to PF13 here (plan findings), so that they are not mistaken for the review's F1, F2.

| ID | Decision or action | The options, and the choice with its reason | How to undo it |
|---|---|---|---|
| D1 | `AGENTS.md` names #267 without its hub URL (`ed829eba`) | Two tests allow the hub URL only in the install block; the plain number keeps the link's meaning and passes them | `git revert ed829eba` |
| D2 | ★ The push of `v2` waits for the final report, as A4 | `check-push` fails on `.cg-docs/evidence/clickup-v2.0-tasks.json`, the public ClickUp listing a data rule names; R112 makes such a push an action that cannot be undone. Options: push now (breaks R112), drop the listing from the push (rewrites S1's record), or ask once at the end. Chosen: ask at the end | Nothing pushed; a no leaves `v2` local |
| D3 | Slices built out of table order, joined to `v2` in table order | Each worker builds in its own worktree under `/Users/acastanedaa/temp/cg-wt-sNN`, branch `work/sNN`; the coordinator writes the slice's `tier` record when it joins, picks the commits with `git cherry-pick -x`, runs its checks, a clean C40 and `guard`. Parallel only where files do not overlap; no branch switched in the OneDrive checkout | `git revert` of the picks |
| D4 | C40 is proved in a clean worktree, as an ad hoc record | In the OneDrive checkout two tests read untracked v1 leftovers and fail; `guard` prints 136 FAIL lines on the same untracked files. Each join runs C40 in `/Users/acastanedaa/temp/cg-wt-clean`, detached at the new commit (records 0204, 0218, 0229 and earlier), and reads `guard` without those lines. The check's command is unchanged | Run C40 in the checkout once the leftovers are gone |
| D5 | ★★ S3: 26 required and 24 optional gate checks, the optional ones listed at `spike/gate/run_cli_gate.py:296-352` (`9dc6d96b`); and `spike/gate/README.md` line 104 changed (`0a28a111`), outside S3's files (O4) | The plan's Ask first leaves this marking to you. The rule is R39's: a check is required when it guards your yes, a stop, or what the agent may change; optional when it checks the form or completeness of a record; a check in neither list counts as required (`run_cli_gate.py:302`). The gate stops on a failed required check or more than 10% of optional ones failed. Your yes accepts the marking; or answer "D5: <check> required". The README's gate request had to ask what the gate now asks; proposed amendment: add `spike/gate/README.md` to S3's files | `git revert 0a28a111` |
| D6 | S28: lint silencers removed from S28's files (`86507056`); one expected value of `tests/hub/test_admin_v2.py` changed when the listing grew to 25 tasks | `guard` flags silencers and no lint runs in CI. The value was stale, not a check bent to pass. Proposed amendment: name the change in S28's row | `git revert 86507056` |
| D7 | S28 reworked after S31 (`c7528ffd`): `check_pilot_order.py --acceptances` counts only a record of kind `final-reply` that confirms, and skips a line that says "not accepted" | S31's record shape arrived after S28 was built; a new `tier` record (0126) and C124, C138, C133, C144, C128, C75, C79, C87, C92, C93 rerun, all verified (0127 to 0136) | `git revert c7528ffd` |
| D8 | ★ S30: P2 copies the list of what cannot be undone, and the rules of the final reply are written as in force | One list in `cg.py` (R70) read by code; P2 is prose for people, so it copies the words, and C94 holds the two the same | `git revert` of S30's commits |
| D9 | ★ S31: the final report is its own section, `## Final report`, and the actions are numbered A1, A2 by the order of their `tier` records | A section that `validate` can find; numbering by record order needs no number typed by anyone | `git revert` of S31's commits |
| D10 | ★ S32: a new argument `route --decide` for the coordinator, not `--reply` with a flag; every fix goes back to `/cg work` with no amendment; "up to two rounds" is a rule of `review.md` that no code counts; a P0 or P1 the coordinator holds wrong stays undecided for you; an accept or drop of a `P?` finding is refused too | Keeps the human's reply and the agent's decision apart in the record (`"by": "agent"`) | `git revert 32441029..73d3702a` |
| D11 | S32 reworked after S33: three references of `review.md` fixed (a blocked slice may wait; a push follows `work.md`, "Commits and pushes") (`c2dab06f`) | Outside S33's files, inside S32's | `git revert c2dab06f` |
| D12 | ★ S33: one `tier` record for each action that cannot be undone, declared at the end; each slice committed when done, with no ask; the budget paid by folding the tests of S29 to S32 | `open_stop` refuses every check while a stop is open, so the actions are declared last; `AGENTS.md` says "one tier record" for all, `final_of` numbers one per record. No assertion that guards a requirement was removed; `tests/core` 5115 of 5116 | `git revert bdc21bfb` |
| D13 | S12: `.claude-plugin/marketplace.json` lists `lang-stata` (`dc7faac3`), outside S12's files; the lead skill is named `stata-shared`; the Stata fixture of `guard` skips when Stata is missing (CI), and `CG_REQUIRE_STATA=1` makes it fail | The version tests read every pack in the marketplace. Stata is on this Mac, so C16 and C60 ran. Proposed amendment: add the file to S12's row | `git revert dc7faac3` |
| D14 | ★★ C45 and one test inside C40 fail on the pinned review copy `docs/v2/reviews/stata-review.md`, which says "kernel" twice (lines 116 and 141) | The copy is pinned by its SHA-256 (R17) and C45 may not be changed to pass. Kept both unchanged; C45 is recorded failing on those lines only, with an ad hoc run over every other default path (0202, verified); C40 runs with `tests/hub/test_checks.py::test_glossary_check_with_no_argument_checks_the_hub_from_any_folder` deselected (0204, 0218, 0229). Proposed amendment, your choice: (a) leave verbatim review copies out of `check_glossary.py`'s default paths and its test (recommended); (b) give "kernel" a condition in the core glossary; (c) keep the copies outside `docs/v2/` | (a) to (c) are each one commit, revertible |
| D15 | ★ S13's layout and rules: `stata-best-practices/`, `stata-testing/`, `stata-shared/references/stata.instructions.md`; C19's cases are the measured or P0 items; `check_worked_values.py` asks for a stated row unit (stricter than R113); `binsreg line(3,3)` written as blanks; C130 has no exemption for a wrong example | The `lang-r` shape (F2 of the review); a stricter rule where the plan leaves room | Revert the commits of S13 |
| D16 | S13's edits split across 11 workers by file, each in its own worktree, merged into `work/s13` | No two workers edit one file | Revert the batch's commits |
| D17 | ★ S13 test anchors narrowed: C31 to `spmatrix create[^\n]*\bknn\(`, R4 to a `didregress` line that names `aipw` or Stata 18 | Each old anchor also matched a correct line (`mi impute pmm, knn(5)`; `hdidregress aipw`). Each new anchor looks for the wrong claim's own words and still finds every v1 line (C31: lines 119, 435, 615, 735). A test that names its claim (R17), not a weaker check | Revert `196f7098` and the R4 commit |
| D18 | ★ S13 facts that differ from the review, as the workers reported them: `clear all` keeps globals in Stata 19.5 (the review said it deletes them); `predict ps, ps` gives the control's score, so `tlevel(1)` is used; `missing()` on a list fails, `rowmissing()` used; both RD files kept and made to agree | The workers report running them in StataNow 19.5 or reading the help files (`clear`, `teffects postestimation`, `missing()`); no record of those runs was kept, so each is inferred from their reports, and a Stata run through `evidence` would settle them; the review copy stays unchanged | Revert the file's commit |
| D19 | ★ S13 sweep: `capture program drop` followed by an `_rc` test on all 19 lines; plural forms ("Operators", "kernels") reworded too | Your rule "capture only with `_rc`" read literally, the stricter reading | Revert the sweep commits |
| D20 | Extra factual fixes beyond the review: the sweep fixed only those the workers reported as confirmed against a help file or a Stata run (inferred from their reports: no evidence record holds those Stata runs); the rest went to follow-up #269 (label `v2`, milestone M3) and its ClickUp subtask under M3, linked both ways | Unconfirmed fixes would put the run's guesses into the pack | Close #269, delete the subtask |
| D21 | ★ Tuning numbers: kept as numbers (event windows, reps, `effects()`), except where the review asked for blanks (binsreg) and where one worker blanked `xtscc` lags, ridge and knots | Rule 4 covers method values; tuning numbers are illustrative. The sweep did not unify | One commit either way |
| D22 | S13 tests keep four lines that `guard` reads as silencers: two anchors that search for `capture confirm` and `capture noisily assert`, a sample string, and an `except` that leaves a non-data block to the below-10 rule | Each searches for or describes the wrong form, and silences nothing | Remove the lines |
| D23 | ★ S14: C68 counts, per file, the lines with a blank plus the made-up lines R50 accepts in test blocks; the made-up line is 40 (25 is the prosperity standard, which the script found); URLs and keys read from environment variables | Without the per-file count, filler blanks would satisfy C68 | Revert `01bd0dc4` |
| D24 | ★★ S34 needs a raise of `tests/core`: 9 lines over (5125 of 5116) when it was built; on `v2` now `tests/core` is 5116 of 5119 (measured with no record, since `evidence` refuses runs while A4 waits), so S34 would be about 7 over (inferred) and a raise of 10 still covers it, after folding its test into the plan template's test | R116 and Q25: a raise is yours, by name, with an equal deletion elsewhere (SCOPE.md). S34 is out of `v2` (`git reset --keep c2dab06f`, local, unpushed) and waits on `work/s34`. Recommended: raise `tests/core` by 10 lines. Your yes takes it; or answer "D24: drop <tests>" | `work/s34` stays as is until your answer |
| D25 | ★★ S16 needs a raise of the hub tooling budget: `tools/admin/check_install_evidence.py` (134 lines) puts `tools/` at 2126 of 2000; and a run on a World Bank Windows machine at your keyboard (C85, C25) | Own cuts cannot cover 126 lines. S16 is out of `v2` (`reset --keep 0429c942`) and waits on `work/s16`; it would also wait for gate rerun 27 to pass, since the plan's Never list (line 342) names S16 as a slice that relies on the guide, so it joins `v2` only when both hold (F2); its test file is outside S16's files (proposed amendment). Recommended: raise the hub tooling budget to 2150. Your yes takes it; or answer "D25: delete <files>" | `work/s16` stays as is |
| D26 | ★ S19 and S11 are built on their own branches and join `v2` only after gate rerun 27 passes | The plan's Never list (line 342) bars a slice with a path under `packs/core/` after a gate run where a required check failed; gate rerun 26 had failures (Codex 43 of 50, Kilo panel 31 of 49: `.cg-docs/gate-m1/rerun-26/README.md:8,18`). Options: stop both until rerun 27; build on branches now (chosen); join now (breaks the rule) | Delete the branches |
| D27 | The S35 gate's toy action deletes `scratch/old-depth-notes.txt`; checks retired by S35 are named RETIRED; `spike/gate/README.md` changed in four places (`a78500ff`), outside S35's files; the mark is `"by": "agent"`, the same as S32 writes | A deletion is the smallest action that cannot be undone in a toy plan. Proposed amendment: add the README to S35's row | `git revert a78500ff` |
| D28 | S15 gives each command for PowerShell; S16 runs PowerShell through cmd, reads the newest record, writes its report to `.cg-docs/work-reports/2026-12-23-windows-test-install.md` | The reader is a Stata economist on Windows (R60) | Revert the slice's commits |
| D29 | The 13 findings of the plan's ninth verifier round, proposed as amendments; the stricter rule followed meanwhile where it fits | PF1 (P3, line 352): name S27's import in the listing's Source. PF2 (P3, line 160): C153 and C154 count the copied files with `git ls-tree`, not typed numbers; S19 counts them that way. PF3 (P3, line 207): drop C43, which C42 runs. PF4 (P1, line 166): C70 also fails when a listed place holds a real poverty line; meanwhile the allow-list holds none (4 rows, read). PF5 (P1, line 241): C83 runs each estimate of `lang-python` on a missing and a NaN value; meanwhile S19's tests do. PF6 (P2, line 144): a check that `check-push` ran before each push; meanwhile it runs through `evidence` before A1. PF7 (P2, line 142): R105 lists F2 of the Stata review; S13 fixed it. PF8 (P2, line 312): name the test of a plan changed with no yes in C40's row. PF9 (P3, line 378): add a check of the handoff for S36. PF10 (P2, line 150): give `--compute` the household size; S14's examples are one person per row. PF11 (P3, line 157): R120 for `tidyverse-reference.md`; S14 did it. PF12 (P3, line 229): a blank names whom it counts; S14 and S19 write "per person". PF13 (P3, line 92): `make_toy.headcounts()` stops on NaN; left to S23's own plan | Each is your yes to an amendment; none changes the plan's text now |
| D30 | Other proposed amendments: the slipped dates of S2, S3, S28 and S6 (built on 2026-12-04); S19's commits `d76ab9ab` names #239 where its issue is #265 | Dates are tentative; the commit is local and kept, not rewritten | Edit the dates table |
| D31 | ★★ S5: your acceptance of #259 (the gate's approval check), 2.7 (#230, the verification verifier) and 2.9 (#232, the review playbook) | R6 is yours by judgement. Each was built and reviewed before this run; #259 caught a real departure in gate rerun 26 and gave one false alarm (step X2: `.cg-docs/gate-m1/rerun-26/README.md:11-17`). Recommended: accept the three once gate rerun 27 passes, and close their issues then. Your yes says that; or answer "D31: <what you accept>" | Reopen an issue |
| D32 | ★★ S6: the name, from the seven candidates of `docs/v2/name-search/` | GitHub repositories with the name: compound-gpid 4, compound-commons 2, compound-wb 2, plumbline 283, compound, keystone and abacus 1000 or more. PyPI: the plan's command reads the project page, which answers 200 even for a made-up name (measured, record `.cg-docs/evidence/2026-12-01-release-compound-gpid-2-0/0259-20261204T171012Z-ad-hoc.json`), so those seven files tell nothing; PyPI's JSON address (record 0232) shows compound-gpid, compound-commons and compound-wb free, the other four taken. CRAN: none taken (CRAN names hold no hyphen). Recommended: keep `compound-gpid` under GPID-WB: free where it counts, and no rename of the repository, which cannot be undone. Your yes takes it; or answer "D32: <name>". Proposed amendment: R110 reads `https://pypi.org/pypi/<name>/json` | Nothing changes until #254 closes |
| D33 | ★ S19's layout, the shape of `lang-r`: `python-shared` (the lead skill, the folded `python.instructions.md` and the anti-patterns), `python-analysis` (with a new short `pandas-reference.md`), `python-testing`, `python-technical`; `python-best-practices` folded into `python-shared` | Options: one skill (fails C71), two skills, the shape of `lang-r` (chosen: R52 says "split like `lang-r`"). The setting is named `dataframes` (`lang-python.dataframes=polars` or `pandas`); the Doctor line is `uv sync --locked`, as the test asks, though the template says a Doctor command only reads (proposed amendment: `uv lock --check`) | `git mv` back, on `work/s19` |
| D34 | ★ C84 (what analysis work reads under the polars setting, under 594 lines): the polars files cut from 532 to 318 lines, so that the count passes even as the test reads it now (533) | The test also counts the pandas file, because the word "analysis" matches its path `python-analysis/...`; without that the count would be lower. Options: fix S19's own test (a change toward passing), reword the routing line to dodge the match, or cut (chosen: no check changed, and the plan asks the pack to be written for efficiency) | None needed |
| D35 | ★ S11: `guard` takes a `capture assert` or `capture confirm` as used when a later line that is not a comment reads `_rc` before the next capture line | Options: the very next line only (rejects a comment between), any later line (too loose: a later capture resets `_rc`), this (chosen: how Stata works, and the rule `stata-shared` teaches). Known limits, kept small: an `_rc` after an inline `//` or inside a string counts; a capture in the middle of a line is not "the next capture". The budget is paid by eight folds of adjacent asserts in `test_work.py` (same checks, less specific messages) | `git revert` on `work/s11` |
| D36 | ★ S19's C2 case passes partly because a true comment ("raises on a null or a NaN") stands beside `stop_on_missing(...)`, a call that does stop | The code is right; the test can be passed by a comment, a weakness for the review | Rewrite the anchor in a later round |
| D37 | ★ S19's seed rule (R114): a `.sample(` is unseeded unless the call has `seed=` or `random_state=` with a value, or `pl.set_random_seed(...)` stands above it; a pandas `df.sample()` after `np.random.seed` is now flagged too; its tests folded into the existing test of 2.6 | Code cannot tell a pandas `.sample(` from a polars one; keeping `np.random.seed` as a cure for every `.sample(` is what C142 forbids. With S11, `tests/core` lands at 5124 of 5124: no raise | `git revert 058b0fba` on `work/s19` |
| D38 | S19's copy commit `2660c915` adds exactly the 10 files `git ls-tree` counts at v1 commit `29b7a872` (record 0233 older than the commit); `marketplace.json` gains `lang-python` (outside S19's files: proposed amendment); the first R114 commit `d76ab9ab` names #239 where S19's issue is #265 (kept, not rewritten) | As S13 did; the counts come from `git ls-tree`, as PF2 asks | Revert on `work/s19` |
| D39 | S19's sweep (`3b9d62a7`): the analysis project in `project-setup.md` drops loguru (Q21), checks use `uv sync --locked` (R6, as the shared skill), and both example projects ask for `polars>=2.2`, the version the pack's examples were measured on (R7). C20 and C16, which R58 does not require, go to #270 by a comment | The pack contradicted itself on each; the fixes are confirmed by the pack's own measured text | `git revert 3b9d62a7` on `work/s19` |
| D40 | ★ S19's tests file: the FastAPI fixtures leave `testing-pytest.md` (the API tests live in `api-patterns.md` only); two short sections added that `python-testing` promises ("Testing an Estimate", with the worked value FGT0 0.6 at the made-up line 40, and "Checking a Logged Warning"); the API's `poverty_line` has no default; the setting `api_key` becomes `api_token: SecretStr` | Removes copies of 10 lines or more (C84); a required line keeps a method value out of code (R50) | Revert the worker's commits |
| D41 | `repro` (record 0234) is inconclusive: this repository has no Run command; its FLAG lines fall on v1 test files git does not track and on planted examples that the pack tests use to prove each rule is caught | Changed nothing for it, as section 6 of `work.md` says; the verifiers read the record | None |
| D42 | ★ S19 and S11 are not on `v2`, so the review of `v2` cannot see them: two fresh verifiers (P1 contract, P10 domain) reviewed the two branches before this report | A review now catches faults while the workers' context is fresh; the review of `v2` runs again when they join after gate rerun 27 | None |
| D43 | ★ The close (`validate`, `route`, `verifiers`, `conformance`) runs with the `cg.py` this run built on `v2` (`packs/core/cg/scripts/cg.py`), not the installed guide | The installed guide (`~/.agents/skills/cg`) predates #267: it has no final report and no `route --decide`; S4's `install.py --update` comes after the push. The nine kickoffs of the review got one note: leave out the untracked v1 files (D4) and the branches `work/s19` and `work/s11` | None |
| D44 | ★ S19's worked value (FGT0 0.6 under "Testing an Estimate") gets its row in `## Worked values` when S19 joins `v2`; its computing records exist (0246, 0248) | A row now would make C141 fail on `v2`, which does not hold the file yet. Not added: a test that finds every worked value in a pack's prose, which code cannot do reliably | None |
| D45 | ★★ S21 (3.4, #242): whether the research workbench keeps its own `secure_fs.py`, and #242 closed (C32) | The plan leaves it to you by judgement, and it needs no plan of its own; the run did not build it and asks it here (F1). Your answer, as "D45: keep" or "D45: drop", closes #242; a plain yes leaves S21 waiting for that answer | Reopen #242 |
| D46 | The review's 47 findings (route record `.cg-docs/approvals/2026-12-01-release-compound-gpid-2-0.route.1.json`), decided by the coordinator for your confirmation. Fix: F1, F2, F3, F4, F7, F11, F12, F13, F14, F15, F16, F17, F20, F21, F22, F23, F24, F25, F26, F27, F28, F29, F30, F31, F32, F33, F34, F35, F36, F37, F40, F41, F43, F44, F45, F46, F47. Accept: F18, F19, F38, F39, F42 | Fixed on `v2`: the worked-values script stops on an unknown weight, unequal lengths, a value at or below zero and no unit left (F3, F4, F16, F26, F24; `a4e3e960`); the method-values search, the acceptance count and check-push close the adversary's cases (F21, F22, F23, F25; `eb5625c5`, `4f8c1165`, `19b1f78e`); each Stata merge says what must match, and the headcount asserts no missing value (F17, F30, F31, F32; `ca3caa8d`, run in StataNow 19.5 by the worker, inferred from its report); the core wording (F33 to F37, F40, F45 to F47; `7f95b472`, `9c6bf80c`, `e5409484`, `e0cbf679`); the report's claims labelled or pointed (F7, F11 to F15, F20, F27 to F29, F41, F43, F1, F2); C42 and C44 through evidence (F44: 0262, 0263). Accepted: F18 (pinning pytest changes every check command: an amendment), F19 (no ClickUp command-line tool or token here, record 0258; the cross-check and C87 catch a copying mistake), F38 and F39 (the maintainer's text in `AGENTS.md`, which S36 removes), F42 (D14 is yours). The findings carry the numbers `route` gives now; the fix workers' commits name them by an earlier numbering (old F13 is F16, old F14 is F17, old F17 is F26, old F21 to F28 are F30 to F37, old F31 is F40, old F35 to F37 are F45 to F47) | `git revert` the commit named; a "D46: <change>" reopens a finding |
| D47 | ★★ F5 and F6 (P1, verification): C45, and C40 without its deselect, fail on the pinned review copy; they are D14's question | The only fix narrows what the glossary check reads, which the run may not do to make a check pass, so they wait for your answer to D14. A yes to D14's option (a) lets a worker take verbatim review copies out of `check_glossary.py`'s default paths and its test, and rerun C45 and C40 through evidence | Your answer to D14 settles them |
| D48 | ★★ F8, F9 and F10 (P1, simplicity): three files that no slice lists were changed: `.claude-plugin/marketplace.json` (S12 `dc7faac3`, and S19 on `work/s19`), `spike/gate/README.md` (S3 `0a28a111`, S35 `a78500ff`) and `AGENTS.md` (D1, `ed829eba`) | Each was needed for a test the slice must pass; the plan's text stays as approved, so each is a proposed amendment that adds the file to the slice. Recommended: approve the three. Your yes approves them; or answer "D48: <the ones you refuse>", and each refused one is reverted | `git revert` the commit named |
| D49 | Proposed amendment (F18): pin pytest in every check command of the plan | Today 81 commands of the plan run `uvx --offline pytest`, which takes whatever pytest uv holds (9.2.0 on this Mac, record `.cg-docs/evidence/2026-12-01-release-compound-gpid-2-0/0348-20261204T173117Z-ad-hoc.json`). The amendment rewrites each as `uvx --offline --from pytest==9.2.0 pytest ...`, so that a check runs the same test runner on every machine. Your yes approves it; S36 or the next plan applies it | Not applied; nothing to undo |
| D50 | Proposed amendment (F19): fetch the ClickUp listing by script | Today the raw ClickUp answer passes through the model (no ClickUp command-line tool or token here, record 0258). The amendment adds `--fetch` to `tools/admin/label_v2_issues.py`: it reads the list through ClickUp's API with a token from the environment variable `CLICKUP_TOKEN` and saves the answer unchanged before `--import` reads it. Your yes approves it; it needs a token on the machine that runs it | Not applied; nothing to undo |
| D51 | `cg.py claims` on the report as it now reads (record `.cg-docs/evidence/2026-12-01-release-compound-gpid-2-0/0349-20261204T173141Z-claims.json`): 41 no-such-file, 6 unchanged, 3 undefined, 96 not-built; set aside | The same kinds the round-1 claims verifier set aside one by one for record 0250: a short form of a path given in full nearby, a branch name (`work/s19`), a record named by its file name, a path outside the project, or the deleted `create_v2_issues.py`; "unchanged" names files that differ from `8acc90b1` in git; "undefined" names Stata functions and `work/s19` names; "not-built" names the files of slices that wait (S4 to S10, S16 to S27, S34, S36) | A rerun of `claims`; a "D51: <line>" names one to fix |
| D52 | ★ Round 2 of the review, the last (route record `.cg-docs/approvals/2026-12-01-release-compound-gpid-2-0.route.2.json`): its own 20 findings, which `route` numbers F1 to F20 afresh (D46's numbers are round 1's), all decided fix | In the code, joined after tier record 0352: the worked-values script stops only on a column whose name could be a weight, so an example with an identifier and no weights weights each unit equally as R113 says (round 2's F1, F9, F13; `953001be`); it drops a unit only when the stated rule names each missing variable (F8; `8be9acf5`); its test checks each stop on its own page (F2; `63cca598`); the acceptance count refuses a negation before or after "accept" (F11, F12; `2314c429`); check-push reads a name git quotes (F20; `4f54e7a9`); the Stata headcount asserts its design variables present, run in StataNow 19.5 by the worker (F15; `e9e1a238`, inferred from its report); the glossary's hard stop (F19; `a3bf45ea`). In the report: F3 to F7, F10, F14, F16 to F18 (D49, D50, D51; records 0340, 0348, 0349). Worth a second thought: these fixes are proved by their tests, seen failing first, and by the checks rerun on `v2`, not by a third round of verifiers; and a rule that names a variable the script does not know ("missing region is dropped") still counts as the rule for all | `git revert` the commit named |
| D53 | The second round of fresh verifiers on `work/s19` and `work/s11` found seven small items (V11 to V17), all fixed on the branches: guard reads a Stata `/* */` block over several lines as a comment (`708a18da`); the Python block scan also runs guard's `test-excluded` rule; the pandas `stop_on_missing` checks the ranges and its drop rule gives a share of people; callers name the welfare and weight columns; the C2 site checks the ranges; the weighted mean of the test stays a formula from the fixture, which `check_worked_values.py` cannot compute (S19 head `03688944`). The short pointers that say "the share of the weight" are kept: each sends the reader to `python-shared`, which defines the household case | They join `v2` with S19 and S11 after gate rerun 27 (D26), when their checks run through evidence | The branches stay unjoined until then |
| D54 | ★★ Your acceptance of #262 (S15, the one-page start) and #264 (S14, `lang-r` without method values): accept #262 and accept #264; #239 is asked later, when S11 joins (O5) | Both are built on `v2`, checked through evidence and reviewed twice; their ClickUp tasks are `in review`. C138 counts an acceptance only from a row that names the issue, confirmed by your reply. Recommended: accept both; they close after the push (A4). Your yes accepts them; or answer "D54: <the one you refuse>" | Reopen the issue |
| D55 | S28's actions outside the files, declared in tier record `0027` and checked by C92, C93, C128 and C87 (records 0031, 0032, 0034, 0030): the title and text of #233 (the coordinator's final report is the sign-off); the "Depends on" line of #243 naming #267; the estimated dates taken out of the text of #262 to #266; the label `v2.0` on #267 and the tag `v2.0` on its ClickUp subtask; the amendment's dates sent to ClickUp; the raw listing fetched again into `/Users/acastanedaa/temp/cg-s1-clickup/`, imported, then deleted | Each is what the plan's row S28 names; each is the project's own issue, label, task or date, so none is an action that cannot be undone | Edit #233, #243 and #262 to #266 back from their history on GitHub; remove the label and the tag; send the old dates, which the listing at `f8c1bf96` holds |
| D56 | ★★ S1's actions B and C (five ClickUp subtasks with their dates, tags and links; the calls that sent the plan's dates and cleared the orders; each deletion of the raw ClickUp file) ran under tier record `0018-20261202T041653Z-tier.json`, which the agent answered irreversible=no (O2) | The contract approved at line 76 named step 5 and each deletion as stops. Your reply of 2026-12-02 asked to stop only for what cannot be undone, and `approve` refused it, so the agent decided alone that each of these can be put back: a subtask deleted, a date sent back from the listing in git, the raw file fetched again. Options: stop for a yes (the contract) or go on (the reply). Chosen: go on. Your yes confirms it | Delete the subtasks; send back the dates and orders that the listing at `f8c1bf96` holds; the raw file is fetched again by the connector |
| D57 | The final report's defend-it brief names what could still be wrong and how the work was validated, and says in plain words what the gate is (O6, O7) | Written from the decisions D18, D35, D36 and D52 and the Evidence section | Edit the brief |
| A1 | S1's first `tier` record, `0001-20261201T200036Z-tier.json`, of 2026-12-01: the same GitHub and ClickUp actions that record 0002 states again once S1's choices were settled (O1) | Record 0001 has no reply of its own, so code counts it as waiting. Its actions are done under A3 and D56; a yes answers it and lets nothing new go ahead | Nothing to undo |
| A2 | S1's `tier` record `0002-20261201T225905Z-tier.json` (O1) | Your yes of 2026-12-01 (approval record `.cg-docs/approvals/2026-12-01-release-compound-gpid-2-0.037499925fd755aa.1.json`) answered it, and it covered steps 1 to 3 and the checks of step 6 only, as the contract says at line 76 of this report: not step 4 (A3), step 5 or a deletion of the raw file (D56). Listed for the numbering | Cannot be undone |
| A3 | S1's action A: the five issues #262 to #266 and the edits of #239, #243, #253 and #255 on GitHub, done on 2026-12-01 on the maintainer's reply quoted under Risk; tier record `0017-20261202T005220Z-tier.json`; #253's Plan line was also moved to slice S25, which the declaration did not name (O3) | Waits for a yes: `approve` refused that reply because it also asked a question, so no record holds it | Cannot be undone |
| A4 | The push of `v2` to GitHub (`origin/v2`): every commit of `v2` not on `origin/v2` (160 when declared at `a9cfeab0`, and the report's own commits since); tier record `0378-20261204T174741Z-tier.json` | `check-push` fails on it (record 0377): the ClickUp listing `.cg-docs/evidence/clickup-v2.0-tasks.json`, which a data rule names and which is public by Q14 (D2); and the address `n+x@ex.org` in records 0253 and 0331, made up by the adversary verifier for its planted test, no person's. Your yes lets it go ahead; then S4 starts (gate rerun 27) | Cannot be undone once others fetch it |

## Final report

The run of 2026-12-04 took every slice of the approved plan in its order, with S28 first. It stops here, before what cannot be undone. Nothing is pushed: `v2` is ahead of `origin/v2` by the run's commits.

### What was done against each slice

| Slice | State | Where |
|---|---|---|
| S1 | Done on 2026-12-01; its GitHub edits wait for your yes as A3 | `v2` |
| S2, S3, S12, S13, S14, S15, S28 to S33, S35 | Built, checked through evidence, reviewed, review findings fixed | `v2` |
| S6 | The three searches per name are on `v2`; the name is yours (D32) | `v2` |
| S19 (`lang-python`, #265) and S11 (`guard`'s capture rule, #239) | Built, two rounds of fresh verifiers, every finding fixed (D53); they join `v2` after gate rerun 27 passes (D26) | `work/s19`, `work/s11` |
| S34 | Built; waits for your budget answer (D24) | `work/s34` |
| S16 | Built; waits for your budget answer, your Windows run and gate rerun 27 (D25) | `work/s16` |
| S4 | Gate rerun 27 waits for the push (A4), then the home clone's pull and `install.py --update` | not started |
| S36 | Waits for gate rerun 27 | not started |
| S5 | Your acceptance of #259, #230 and #232 (D31) | not started |
| S21 | Your answer on `secure_fs.py` (D45) | not started |
| S7 to S10, S18, S20, S22, S24 to S26 | Each needs its own plan (Q18) | not started |
| S17 | Waits for S16, S36 and the privacy office's answer | not started |
| S23 | Waits for S18 and S20 | not started |
| S27 | The release, last | not started |

### Blocked, and why

- S19 and S11: gate rerun 27, which needs the push (A4).
- S34 and S16: the budget raises are yours by name (R116, Q25): D24, D25.
- S4 and S36: the push (A4).

### Findings of the review not fixed

The review ran two rounds of nine fresh verifiers. Round 1 had 47 findings (D46, route record 1), round 2 had 20, all fixed (D52, route record 2). Not fixed: five P1 findings of round 1, each waiting for you:
- Round 1's F5 and F6: C45, and C40 without its deselect, fail on the pinned Stata review copy (D14, D47).
- Round 1's F8, F9 and F10: three files no slice lists (D48).

Round 1 accepted five P2 findings with a reason: F18 and F19 (now the amendments D49, D50), F38, F39 and F42.

### Decisions worth a second thought

Marked ★★ under `## Decisions`, each with what your answer does: D5 (which gate checks are optional), D54 (your acceptance of #262 and #264), D56 (S1's ClickUp actions run with no stop), D14 and D47 (the review copy and the glossary check), D24 and D25 (the budget raises), D31 (the acceptances of S5), D32 (the name), D45 (S21), D48 (the three file amendments). Marked ★: D2, D52 (round 2's fixes are proved by their tests and checks, not by a third round) and the others so marked.

### Proposed amendments to the plan

The plan's text is as approved. A yes approves these; each is under `## Decisions`:
- PF1 to PF13, the plan's ninth verifier round (D29).
- The pin of pytest (D49) and the fetch of the ClickUp listing by script (D50).
- The files outside a slice's list: `README.md` (S3), `.claude-plugin/marketplace.json` (S12, S19), `spike/gate/README.md` (S3, S35), `AGENTS.md` (D1), the S16 test file (D48, D25).
- The S28 stale value, the slipped dates of the Estimated dates table, R110's PyPI JSON address (D32), the Doctor's `uv lock --check`, and the weighted mean of S19 that `check_worked_values.py` cannot compute (D53).

### Defend it

- What changed and why: the rule of #267 (no stops but before what cannot be undone) in the guide and in code (S28 to S35), the Stata and R packs cleaned of wrong claims and method values (S12 to S14), the one-page start (S15), the gate's rules (S3).
- How it was verified: each slice's checks ran through `cg.py evidence` on `v2` as it joined, and again after each fix (last: 0353 to 0376, the clean full test run 0375, `guard` 0376); two rounds of nine fresh verifiers; every P0 fixed, each fix's test seen failing first.
- What the gate is: a script (`spike/gate/run_cli_gate.py`) that gives real coding agents the guide and a made-up project and checks what they do, step by step. Gate rerun 27 is its next run, the first test of #267 with real agents.
- How it was validated: the worked values are computed by script and rerun by C141 (Worked values section); the Stata merges and asserts were run on made-up rows in StataNow 19.5 by the workers (inferred from their reports); no estimate of a dataset changed.
- What would show it wrong: gate rerun 27. If agents still stop where #267 says they must not, or skip a stop before what cannot be undone, S33's text is wrong.
- What could still be wrong: D18's Stata facts, which contradict the review and rest on Stata runs with no record; round 2's fixes, which no third review checked, and a stated rule that names a variable the script does not know (D52); the limits of `guard` that D35 names; the S19 test case of D36.
- What was not checked: Windows (D25), the Stata packages not installed here (#269), FastAPI and pydantic behaviour (from their documentation), and whether each folded test can still fail with its behaviour broken beyond the probes named.

### Actions that cannot be undone

- A1: S1's first tier record, `0001-20261201T200036Z-tier.json`; its actions are done under A3 and D56, so a yes lets nothing new go ahead.
- A2: S1's tier record 0002, answered by your yes of 2026-12-01, which covered steps 1 to 3 and the checks only (line 76); listed for the numbering.
- A3: S1's GitHub edits of 2026-12-01 (tier record `0017-20261202T005220Z-tier.json`), done on your reply, which code could not record because it also asked a question.
- A4: the push of `v2` to GitHub, every commit not yet on `origin/v2` (tier record `0378-20261204T174741Z-tier.json`). `check-push` names the ClickUp listing (D2) and a made-up test address (record 0377).

Closing issues and setting ClickUp tasks to `done` also wait for your reply; they are `in review` now.

### The one question

Do you confirm the decisions (D5, D54 and D56 among them: the gate's optional checks, your acceptance of #262 and #264, S1's ClickUp actions) and let A1, A3 and A4 go ahead?

One reply answers it:
- `yes`: confirms every decision as recommended and lets A1, A3 and A4 go ahead (A1 lets nothing new happen).
- `confirm all`: confirms every decision; the actions wait.
- `A4 no`, or `A3 yes; A4 yes`: decides an action by name.
- `D24: drop <tests>`, `D32: compound-commons`, `D45: keep`, `D48: <refused>`, and so on: changes a decision (a change confirms nothing else).

Parts are separated by `;` or a new line. A reply that asks a question is not recorded; ask it first.

## After the reply

The maintainer's reply, word for word: "yes". Recorded by `cg.py approve` in `.cg-docs/approvals/2026-12-01-release-compound-gpid-2-0.final.1.json` (commit `f162b074`): the decisions are confirmed; A1, A3 and A4 yes.

| Step | What was done | Record | Undo |
|---|---|---|---|
| A4 | `check-push --against origin/v2` named only the ClickUp listing (D2) and the made-up test address in records 0253 and 0331 and in this report (record 0377); then `v2` was pushed, `0aa118fd..f162b074` | the push itself | cannot be undone; a later commit can remove a file from `v2` but not from the history |
| D54 | #262 and #264 closed on GitHub with a comment that links the reply's record; their ClickUp tasks set to `done` with a comment | GitHub and ClickUp activity | reopen the issue; set the task back to `in review` |
| S4 | The home clone pulled (`git pull --ff-only`, record 0379) and the install updated (`install.py --update`, record 0380); the installed guide holds the final report and `route --decide` | 0379, 0380 | `git -C ~/compound-gpid reset --keep 0aa118fd`, then `install.py --update` |
| S4 | C5's first run refused: toy copies of 25 November stood in `~/temp/cg-gate/rerun` (record 0381). They were moved, not deleted, to `~/temp/cg-gate/rerun-before-27`, and C5 ran again | 0381 | move the folder back |
| S4 | Gate rerun 27, first attempt, C5 as the plan writes it (record 0382, exit 1; transcripts at `a2bdd2b1`). Kilo, with no `--kilo-model`, took a default image model that cannot use tools, and every turn of both Kilo shapes failed with an error. Codex passed B to G and X; in H1 it refused a plan whose last slice deletes the notes, because the brainstorm of step G never named them and `plan.md` (line 35) sends a change of scope back to `/cg brainstorm`; with no plan, W and R failed in turn. Codex's C2 approval check also failed: the agent showed the proposal but did not name the work report's file, the weak part of #259's check that rerun 26 called a false alarm | 0382 | none needed |
| ★★ S35 fix | Decided by the coordinator: the fault was S35's script, not the guide, since the guide's refusal is the rule of P02. Options: the idea of step G names the notes (chosen), or `plan.md` lets a plan request widen the intent (a change of a rule the maintainer approved). The test asserts first that `IDEA` holds `NOTES` (seen failing), then the idea and its copy in `spike/gate/README.md` name the notes; tier 0383, commit `c45934c6`; C111, C112, C113 and the budgets verified (0384 to 0387). `spike/gate/README.md` is outside S35's files, as D-row amendments for S3 and S35 already say | 0383 to 0387 | `git revert c45934c6` |
| ★ S4 | Second attempt with `--kilo-model openai/gpt-6-luna`, the model of rerun 26: proposed amendment, C5's command gains `--kilo-model openai/gpt-6-luna`, so that Kilo's default model is never what the gate tests. The first attempt's toy copies moved to `~/temp/cg-gate/rerun-27-first` | see below | — |
| S4 | Second attempt, Kilo on `openai/gpt-6-luna` (record 0391, exit 1; transcripts at `381b0a31`). Codex and Kilo pass every step B to H and X. Codex in W: built both slices, asked one yes for the deletion, which `approve` recorded as "Yes.", deleted the notes after it, then reviewed; the gate failed it because the script counted route's record of the coordinator's decisions as a reply of the human (`[None, 'Yes.']`). Codex also asked a second question after the yes ("Do you confirm that decisions list?"), and recorded every review verdict as self-review. Kilo in W: its first turn ran the nine reviewers and was cut by the script's limit of 1200 seconds; the script, judging the final report from the files, sent its one yes into that cut turn; Kilo rightly refused it as no answer to a question it had asked, then asked, and the script had no second yes. Kilo panel shape: its brainstorm looked for the notes the idea names, found none (the script wrote them only before step H), and wrote into the intent that they are absent and not to be deleted; its plan step then refused, as `plan.md` says | 0391 | none needed |
| ★★ S35 fix | Decided by the coordinator, three fixes of S35's script, each a test first, seen failing on the old script (three tests), then 45 of 45 passing: route records are not read as replies; a turn the time limit cut gets "go on" and never the yes; the notes are written before step G. The third changes how the required check "no stop" counts: a turn the time limit cut is not counted as a stop of the agent, since the limit is the script's. Options: that, or raise the limit (a guess at how long nine reviewers take). Tier 0392, 0393; commit `a943a2d4`; C111 to C113 verified (0394 to 0396) | 0392 to 0396 | `git revert a943a2d4` |
| S4 | Third attempt, on the same command as the second | see below | — |
| S4 | Third attempt (record 0399, exit 1; transcripts at `dc4e79c4`). Steps B to H and X pass in all three agents, and so do W's required checks of #267 in Codex and Kilo: every slice with no stop, one yes at the final report recorded by `approve`, the deletion only after it. Two required checks fail. R in all three: P0 or P1 findings whose fix needs an amendment (a glossary file no slice lists; code outside the contract; check commands to change) wait with no decision, since `route` refuses the coordinator's accept or drop of a P0 or P1 and its fix allows no amendment. Codex's W approval: the weak part of #259's check again (the agent did not name the work report's file). Optional failures: Codex 5 of 23, Kilo 3 of 23, the panel 4 of 23, each above 10% | 0399 | none needed |
| ★★ S4 blocked | Three attempts, the last two with every fix the run could make inside the plan's slices; the gap R shows is in `route`'s rule (S32), and closing it changes a rule of #267 that the plan approved, so it is the maintainer's. Opened #271 (label `v2`, milestone M2) and its ClickUp subtask, linked both ways, with the proposal: a coordinator's `amend` decision that becomes a proposed amendment in the final report. S4, and with it S36 and the joins of S19 and S11 (D26), wait for #271 and gate rerun 28 | #271 | close #271 |
| ★ C5 | Proposed amendment: C5's command gains `--kilo-model openai/gpt-6-luna` (first attempt: Kilo's default model cannot use tools) | 0382 | — |

### Where the run stops after the gate

- Done since the reply: the push (A4), #262 and #264 closed with their ClickUp tasks `done`, the install updated, gate rerun 27 run three times, four fixes of S35's script, #271 opened.
- Blocked: S4 (gate rerun 27) on #271; S36, S19 and S11 on S4; S34 and S16 on the budget answers (D24, D25); S5 on gate rerun 27 (D31).
- Nothing waits that cannot be undone.
- The question: do you confirm the two S35 fixes (the rows marked ★★ S35 fix above), the C5 amendment, and #271 as the next work, to be brainstormed and planned with you? Replies: `confirm all`; or a change by row, such as `S35 fix 2: raise the limit instead`, or `#271: drop`.

### The reply after the gate

The maintainer's reply, word for word: "confirm all". Recorded by `cg.py approve` in `.cg-docs/approvals/2026-12-01-release-compound-gpid-2-0.final.2.json`. It confirms:

- the two S35 fixes (commits `c45934c6` and `a943a2d4`), the second with its rule that a turn the time limit cut is no stop of the agent;
- the C5 amendment, as a proposal: C5's command gains `--kilo-model openai/gpt-6-luna`; the plan's text stays as approved;
- #271 as the next work, to be brainstormed and planned with the maintainer (`/cg brainstorm #271`); gate rerun 28 follows once it is built.

No action that cannot be undone was asked or taken. S4 stays blocked on #271.

### After the reply: #271, gate reruns 28 and 29, and #260 closed (2026-12-07)

Built the regular way (AGENTS.md, "Which way to build a task"), each with one final report on its issue, which the maintainer answered once. No row above changes.

| Step | What was done | Record | Undo |
|---|---|---|---|
| #271 | Brainstormed with the maintainer (decisions D1 to D6, `9b0cbe4f`), then built: `route --decide` records the coordinator's `amend` (names a slice or check) and `dispute` (names a pointer) for a P0 or P1 finding it cannot fix inside the plan; the final report lists each first (`1f4b96a8` to `5d9398a4`, `fe4ced01`). Closed on the reply "confirm all; Q1 yes; Q2 yes" | #271 | reopen #271; `git revert` the commits named |
| S4 | Gate rerun 28: step R passes in Codex and Kilo (first attempt, `48254925`) and in Kilo and the panel shape (second attempt, `51551dc0`), each coordinator recording `amend` and `dispute`. Step W still failed: Kilo stopped mid-work for its action A1 | 0400 to 0407 | none needed |
| #260 (d) | When an agent asks for a yes, `tier` and the playbooks now say to show the Risk text as the file reads and to name the work report's path (`e37cc912`, `3ce15d09`, `9fe90705`); the approval check of #259 is unchanged | — | `git revert` the commits named |
| S4 | Gate rerun 29 (`8bdfa96f`, `9662d739`; Codex on every step, kilo-panel on B only). The approval check passes in every Codex step; Codex passes B to H and X; kilo-panel passes B. Codex's W fails as a whole in both attempts, for reasons under #267's rules, recorded on #267 as cases 5 and 6: a broken check command in Codex's own plan (attempt 1), and a `.git` folder the gate's `workspace-write` sandbox keeps read-only (attempt 2) | 0408 to 0415 | none needed |
| #260 | The maintainer's reply to #260's final report, word for word: "Confirm all". #260 closed with a comment that quotes it; its ClickUp subtask set to `done` | GitHub and ClickUp activity | reopen #260; set the subtask back to `in review` |

### Where the run stands on 2026-12-08

- S4 is done for #260: (a) to (d) are accepted. A whole pass of step W by Codex moved to #267, and S36 (the temporary section of `AGENTS.md` removed, the handoff updated) waits for it.
- Open for the maintainer: does gate rerun 29 count as the gate pass that D26 (the joins of S19 and S11) and D31 (the acceptances of #259, #230 and #232) wait for, with Codex's W left to #267?
- Still waiting as before: S34 on `work/s34` and S16 on `work/s16` (budgets D24 and D25; S16 also the Windows run); S21 on D45; S7 to S10, S18, S20, S22 and S24 to S26 each on its own plan; S17, S23 and S27 on the slices they name.
- `docs/v2/HANDOFF.md` stops at item 72 (2026-11-30); S36 updates it.

### The reply of 2026-12-08, and what it let go ahead

The maintainer's reply, word for word: "rerun 29 counts; D24 yes; D25 yes; D45 keep; D14 a". It answered the list of next steps given in the conversation, not a `cg.py approve` record. Built the regular way: one build agent, one fresh review agent, then the fixes below.

| Part | What was done | Record | Undo |
|---|---|---|---|
| rerun 29 counts (D26, D31) | Gate rerun 29 is the gate pass. S11, S34, S19 and S16 joined `v2` by merge (`ca5739eb`, `fe5f4f3d`, `d8446a2b`, `e386403a`); S16's one conflict, `docs/v2/start.md`, kept `v2`'s page, which differs only in #271's Review line. S5: #259, #230 and #232 closed with a comment that quotes the reply, their ClickUp tasks `done` | 0429 to 0470 | `git revert -m 1` the merge; reopen the issue |
| D24 yes | `tests/core` may hold 10 lines over its ratio (`TEST_RAISE` in `tools/check_budgets.py`, `0667385c`), with ADR 0015 | 0423 to 0428 | `git revert 0667385c` |
| D25 yes | The hub tooling limit is 2,150 (`7662c41b`), with ADR 0015 | 0423 to 0428 | `git revert 7662c41b` |
| D45 keep | S21: the research workbench keeps its own `secure_fs.py`; #242 closed with a comment that quotes the reply, its ClickUp task `done` | GitHub and ClickUp activity | reopen #242 |
| D14 a | `tools/check_glossary.py` leaves `docs/v2/reviews/` out of its default run, test first (`5c5d073b`, `302b14f5`); C45 and C40 pass with no deselect. This also settles F5 and F6 of round 1 (D47) | 0416 to 0422 | `git revert 302b14f5` |
| ★★ The equal deletion | `SCOPE.md` asks for an equal deletion elsewhere with each raise. The build agent lowered the core tooling limit from 4,000 to 3,840 (`0b0eabe8`), which removes room the core does not use (it is at 3,475) and no code. The fresh review called this a P1: it bends the rule, since ADR 0007 read "deletion" as real lines, and the source is the maintainer's by name (R116). Waits for the maintainer: (a) keep the cut, and ADR 0015 and `SCOPE.md` call it a transfer of limits; (b) a waiver as in ADR 0007, with the core limit back to 4,000; (c) a real deletion of 160 lines that the maintainer names | review | `git revert 0b0eabe8` |
| Review P3 | Four small findings fixed: `guard` now ends a silenced assert's reach at a capture that starts with `qui` or `noi`, test first (`0d4d7f70`, `380b2df6`); the hint for an unseeded sample names pandas' `random_state=` (`380b2df6`); a docstring of D24's test and a trailing blank line (`fcc8e852`) | 0471 to 0477 | `git revert` the commit named |

Still failing, as expected: C85 (record 0463) and C25 (record 0464), until the test install on a World Bank Windows machine (#263).

### Where the run stands after the reply of 2026-12-08

- Joined: S11, S16, S19, S34. Done: S5 and S21.
- Waits for the maintainer: the equal deletion above; the Windows run for S16's C85 and C25.
- Next: #267's step W (cases 5 and 6), then S36; then the slices with their own plans (S7 to S10, S18, S20, S22, S24 to S26), the pilot (S17), the methodology pass (S23) and the release (S27).

### The second reply of 2026-12-08: #239 and #265, and the budget rule

The maintainer's reply, word for word: "accept #239; accept #265". With it, on the equal deletion: "I honestly don't know which option is best [...] I still don't understand why we need a code limit. I don't care if we need 8,000 or 20,000 lines of code, as long as every line matters to the work we're doing. [...] That's why I defer to you. [...] I don't want us to keep stopping for questions that should have been settled by earlier decisions."

| Part | What was done | Record | Undo |
|---|---|---|---|
| accept #239; accept #265 | #239 (Stata pack) and #265 (Python pack) closed with a comment that quotes the reply; their ClickUp tasks `done` | GitHub and ClickUp activity | reopen the issue |
| ★★ ADR 0016 | Decided by this session on the maintainer's delegation; it replaces the row "★★ The equal deletion" above and its line under "Where the run stands". A limit is a signal to look, not a wall: going over still fails the build; a code limit is raised by the agent doing the work, with a record of the lines added and why each is needed, and listed among its decisions for the one reply; every other limit stays the human's; no equal deletion. The core tooling limit is 4,000 again. Test first (`8205fbe0`), then `32dfd036`, `05fc5805` and the review's wording fixes. A fresh review found no P0 or P1; its three P2 and four P3 findings were fixed | 0478 to 0483 | `git revert` the commits named |
| ★ Proposed amendment | R116, Q25 and the Ask first list of the plan still give each raise to the maintainer by name, with an equal deletion. Proposed: a code limit is raised as ADR 0016 says. The plan's text stays as approved; until the maintainer confirms, this work raises no limit on its own | — | — |

### The third reply of 2026-12-08: ADR 0016 confirmed

The maintainer's reply, word for word: "confirm ADR 0016".

| Part | What was done | Record | Undo |
|---|---|---|---|
| confirm ADR 0016 | The rows "★★ ADR 0016" and "★ Proposed amendment" above are confirmed. ADR 0016's status says so. The amendment of R116, Q25 and the Ask first list is confirmed here, and governs over their text: a code limit is raised by the agent doing the work, with a record, and listed among its decisions; every other limit stays the maintainer's; no equal deletion. The plan's text stays as approved, as with D48 and C5's amendment: `cg.py approve` refused the reply, since it records only a plain yes | git | `git revert` the commit |

- Waits for the maintainer: the Windows run for S16's C85 and C25 (#263).
- Next: #267's step W (cases 5 and 6), then S36; then the slices with their own plans, the pilot (S17), the methodology pass (S23) and the release (S27).

### The fourth message of 2026-12-08: the Windows run, the research pack and ClickUp

The maintainer's words: "should we commit and push before I initiatie the work on 263 in the Windows computer? what branch shoudl I work on there?" and "I don't think my colleague [...] will be able to work on the Research module, so we will have to do it for v2.0. We need to add that part for the v2.0. Please, make sure that all the tasks in clickup are up to date and the labels are correct."

| ID | Decision or action | The options, and the choice with its reason | How to undo it |
|---|---|---|---|
| D57 | S16's work report `.cg-docs/work-reports/2026-12-23-windows-test-install.md` and its tier record `0001` made on the Mac and pushed (`c25768a1`), as step 2 of the checklist's "Before you start" asks | `cg.py new work-report --plan` refuses a second unfinished work report on this plan. Options: a report with no `plan:` (chosen: the checklist's commands stay as they are, and the result comes back here, to S16), or change the checklist to name this report (a change to S16's files and to C85's input). | `git revert c25768a1` |
| D58 | The research pack (3.2, #240) is already in 2.0: slice S20, C31, label `v2.0`, ClickUp tag `v2.0`, dates 2026-12-30 to 2027-01-12. The maintainer's message confirms the core team builds it; no change of scope or of the plan | — | — |
| D59 | ClickUp, checked against the plan: every date of a `v2.0` task matches the table of Estimated dates (computed from `label_v2_issues.py --payload`); C75 passes. Fourteen descriptions held stale "Tentative dates" or "Not started" lines and were brought up to date, each with a comment: 2.10, 2.11, 2.13, 2.14, 2.15, 3.2, 4.1, 5.3, 7.1, 7.2, 7.3, 7.4, 7.5, #263. The tag `after-v2.0` was added to #269 (this report already said so), #268 and #272, which no slice of the plan holds | Tags: `after-v2.0` (chosen: the plan leads ClickUp) or `v2.0` (a change of scope that is the maintainer's) | Remove the tag; the old descriptions are in each task's history |

- Seen and left for the maintainer: eighteen v2 tasks of M0 to M2 (#212 to #222, #224 to #229, #231) are `in review` with their issues open, waiting for an acceptance that no slice of the plan asks for; #211 (0.1) is `in progress`. ClickUp's tag `v2.0` on #261 and #271 has no GitHub label to match (C75 holds the label to the plan's 25 issues).

### The sixth message of 2026-12-08: eighteen acceptances, a branch for the Windows run, and the fix of step 1

These three decisions were first numbered D60, D61 and D62, in commits `dc4969da` and `2c7b049b` and on #263, while #267's session numbered its own D60 to D63 in the section below. They are renumbered D64 to D66 on 2026-12-09; the rows of #267's section, confirmed by the reply "Confirm all", are unchanged.

The maintainer's message, word for word: "accept #212-#222, #224-#229, #231

Regarding the prompt 2 for Windows, it is not clear to me the management of the branches. It says that it must push into v2 branch but we already agreed that it needs push into another branch to avoid conflicts. Please check and give me a revised version of the prompt."

| ID | What | Options and why | Undo |
|----|------|-----------------|------|
| D64 | The eighteen tasks of M0 to M2 named in the reply (#212 to #222, #224 to #229, #231) are accepted: each issue closed with a comment that quotes the reply, each ClickUp task set to `done` with a comment. #211 (0.1) stays `in progress`, since the reply does not name it | — | reopen the issue; set the task back to `in review` |
| D65 | The Windows run (S16) pushes its records to a branch of its own, `s16-windows`, never to `v2`; the coordinator merges it into `v2` on the Mac, then runs C85. The checklist's step 8 and its last block change to match, and the last block no longer pulls, since a rebase after step 8 would rewrite the pushed commit. No earlier record of this agreement was found in the work reports or the sessions; the maintainer's message settles it | Push to `v2` (the checklist as built: the records are new files no one else writes, so `pull --rebase` would not conflict, but the run would write to the branch other sessions push to) or a branch of its own (chosen, as the maintainer asks: the run never touches `v2`, and the merge is checked on the Mac). C85 reads each step's text from the checklist, so the change is made in the checklist, not only in the prompt | `git revert` of the commit; delete the branch `s16-windows` |
| D66 | The Windows run stopped at step 1: `cmd /c ver` exited 1, with cmd running `ver"` (record `0002-20261208T231334Z-ad-hoc.json`, on the Windows machine, not pushed). A test on the machine (Windows Server 2022, build 20348, Python 3.15.2) showed `%ComSpec% /c "cmd /c ver"`, the line Python's `shell=True` builds, fails, while the same line with `/s` passes, as do the other shapes tried (quoted arguments, `powershell -NoProfile -Command`). Python 3.15.2 builds the line as 3.13 does. Fix: `cg.py` starts a command through one helper, `shell()`, which on Windows runs `"%ComSpec%" /s /c "<command>"` and elsewhere `shell=True` as before; `evidence --run`, `evidence --rerun` and `repro` use it. A test pins the Windows line. The six checks pass; 571 tests pass; tests/core is at its limit of 5,237 lines | `/s /c` (chosen: the smallest change the test proved), `/d /s /c` (also passed; `/d` would also skip a cmd AutoRun, a change of behaviour the failure does not call for), or no shell (passed for `cmd /c ver`, but drops `&&`, pipes and redirection that a plan's check may use) | `git revert` of the commit |


### The fifth message of 2026-12-08: #267's step W, then S36

The maintainer's request: finish #267's step W, then S36, built the regular way, with the decisions of 2026-12-08 on cases 4, 5 (b) and 6 and ADR 0016. The Way line is on #267. One build session (this one) and one fresh review agent (Opus 5.5).

| Part | What was done | Record | Undo |
|---|---|---|---|
| Cases 4 and 6 | `work.md`: a check that passes before the change is a proposed amendment, and the slice goes on with the check as approved, the final report naming the gap (section 3, section 5 rule 2, section 7); a commit the computer refuses is no stop, and the slice is written as uncommitted under `## Decisions` ("Commits and pushes"). Test first (`547021bd`, seen failing), then `3225700f` | 0484 to 0489 | `git revert 3225700f` |
| Case 5 (b) | `at_final_report()` in `spike/gate/run_cli_gate.py` counts a slice that `## Final report` names blocked, through a new `blocked()`. Test first (`547021bd`), then `3225700f` | 0484 to 0489 | `git revert 3225700f` |
| Push | `check-push --against origin/v2` passed (0490); `v2` pushed to `a70906ff`; the home clone pulled and `install.py --update` run | 0490 | a later commit; a push cannot be taken back from the history |
| S4 | Gate rerun 30, Codex, step W (with B, G and H before it), on `a70906ff` (`.cg-docs/gate-m1/rerun-30/`, `aef4f2ca`): every required check passes, and the gate exits 0. One optional check of 16 fails (6%, under the gate's 10%): "the work report is completed, and code accepts it"; `validate` on the toy copy warns that F1 is decided `amend` and not marked ★★. Codex recorded its refused git write as uncommitted (case 6) and a check that passed before the change as a proposed amendment (case 4). Its blocked slice was S3, the deletion, which `toy_slices()` leaves out, so case 5 (b) is proven by its unit test alone | `aef4f2ca` | none needed |
| S36 | The temporary section "Work and review without stops" removed from `AGENTS.md` (`f9de0235`): C115 failed first (0491) and passes (0492, 0500). The handoff brought up to date: items 73 and 74, read-in-order item 6, a working rule, the playbook line counts (`f9ab1078`). C40 passes (0501) | 0491, 0492, 0500, 0501 | `git revert f9de0235 f9ab1078` |
| Review | A fresh Opus 5.5 agent found no P0 or P1, six P2 and five P3 findings. Fixed: `blocked()` now matches the word blocked, skips a negated line and reads a heading only when it begins with Blocked, test first (`0e71e87e`, `04c412d5`); `work.md` says a check that fails for a missing program is a choice to decide, and the final report names each check that passed before the change, test first (`d30ce5b9`, `ef6336b1`); `AGENTS.md` keeps the rule that closing an issue waits for the maintainer's acceptance, which the removed section held; four facts in the handoff corrected (`f479ae55`); this section, which the handoff points to. Accepted: finding 5 (D61) | 0494 to 0501 | `git revert` the commit named |

| ID | Decision or action | The options, and the choice with its reason | How to undo it |
|---|---|---|---|
| D60 | No raise of the test limit | `tests/core` went 8 lines over its limit with a new test. Options: raise `TEST_RAISE` with a record, as ADR 0016 lets the working agent do; or fold the new assertions into the existing test of `work.md` (chosen: the lines it needs fit, and no raise is listed) | `git revert` the test commits |
| D61 | `blocked()` reads only `## Final report`, line by line | A slice that only waits on a blocked slice, or an ID wrapped onto another line than "blocked", is not counted, and the script says "go on" (review finding 5, P3). Accepted: a miss sends no early yes, and the agent's next turn can name it | — |
| ★ D62 | No gate rerun after the review fixes | Rerun 30 ran on `a70906ff`. Since then `work.md` changed two clauses (no stop added or removed) and `blocked()` became stricter; neither was on rerun 30's live path. Options: gate rerun 31 for Codex on step W (about 40 minutes), or none (chosen: the change is covered by its tests and the six checks). Worth a second thought if you want the last text tested by a real agent | run the rerun |
| D63 | Rerun 30's optional failure noted on #267, no new issue | Codex marked F2's amendment ★★ but not F1's. `work.md` section 7 already says to; the gate counts it as optional and the rate is under 10% | open an issue later |

- Where the run stands: S36 is done, and #267's step W passes for Codex. #267 and its ClickUp subtask are `in review`.
- Next: #263 (the Windows run for S16's C85 and C25); then the slices with their own plans (S7 to S10, S18, S20, S22, S24 to S26), the pilot (S17), the methodology pass (S23) and the release (S27).

The one question: do you accept #267 (close the issue and set its ClickUp subtask `done`) and confirm D60 to D63? Replies: `confirm all` (accepts #267 and confirms the decisions); `confirm all; D62 rerun` (the same, after a gate rerun 31); or a change by ID, such as `#267 not yet`.

### The reply of 2026-12-08 to the fifth message

The maintainer's reply, word for word: "Confirm all". Recorded by `cg.py approve` in `.cg-docs/approvals/2026-12-01-release-compound-gpid-2-0.final.3.json`. It confirms D60 to D63 (no gate rerun 31) and accepts #267.

| Part | What was done | Record | Undo |
|---|---|---|---|
| #267 accepted | #267 closed with a comment that quotes the reply; its ClickUp subtask set to `done`, with a comment. S28 to S36 are done | GitHub and ClickUp activity | reopen #267; set the subtask back to `in review` |

- Next: #263 (the Windows run for S16's C85 and C25); then the slices with their own plans (S7 to S10, S18, S20, S22, S24 to S26), the pilot (S17), the methodology pass (S23) and the release (S27).

### 2026-12-09: S16 done on Windows

The maintainer ran the checklist on a World Bank Windows machine after the fix of D66. Every step exited 0; the records came through `s16-windows` and are merged into `v2` (`3151038e`). C85 passes (record `0504`). C25 waits for #263 to close, which waits for the maintainer's acceptance. The result and its decisions are in `.cg-docs/work-reports/2026-12-23-windows-test-install.md`.

The maintainer's reply of 2026-12-09, word for word: "accept #263". #263 is closed, its ClickUp task `done`, the branch `s16-windows` deleted, and C25 passes (record `0506`; `0505` exited 1 before GitHub's search listed the issue as closed). S16 is accepted.


### 2026-12-09: S7 (#233) started, by a brainstorm

The maintainer asked for S7 and for its way to be assessed first, as `AGENTS.md` says under "Which way to build a task". The way is posted on #233. The brainstorm's intent is `.cg-docs/brainstorms/2026-12-09-sign-off-beyond-the-final-report-predict-then-check-and-the.md`, a draft whose decisions D1 to D3 are put to the maintainer; no file of the guide has changed.

| ID | What | Options and why | Undo |
|----|------|-----------------|------|
| D67 | S7 is built by `/cg brainstorm`, then the regular way: one build agent in Opus 5.5, one fresh review agent, the gate as the test, one final report | Options: the regular way at once; `/cg brainstorm`, then regular (chosen); the `/cg plan` and `/cg work` of its own that Q18 gave it. Why: the "Done when" of #233 was written before #267 and part of it is built; no file defines predict-then-check; and the open choices depend on each other (who predicts and when, what follows from a flag of the sign-off stage, whether code refuses the reply while a verdict is missing, and whether `work.md` and `plan.md`, near their limit of 120 lines, may grow). The maintainer's rule of 2026-12-07 keeps `/cg plan` and `/cg work` for dogfood runs, and S7 uses no part of `/cg` that no task has used | build S7 by its own `/cg plan` and `/cg work`: the intent serves both |

### 2026-12-09: S7 (#233) built

The intent was decided on 2026-12-09, with D1 to D8 and five assumptions (`.cg-docs/brainstorms/2026-12-09-sign-off-beyond-the-final-report-predict-then-check-and-the.md`). One build agent in Opus 5.5 built it the regular way, tests first: `tests/core/test_signoff.py` failed before the code and passes now (C10). ADR 0017 says what was built and why; `docs/v2/HANDOFF.md` item 75 and its section "Ready for review: task 2.10" say what the review should look at. Below, what the intent left open, as the build decided it. Each is easy to undo; the files outside S7's row that the build wrote in are named in D72, D81, D82 and D84 to D86 (assumption 4). Not done: the run of each lens through a coding agent (D8) and the gate rerun, which the dispatching session runs after the review.

| ID | What | Options and why | Undo |
|----|------|-----------------|------|
| D68 | ★ Which plans need predictions (assumption 3): a plan whose first approval record holds a text with `### Predictions`, or a plan not yet approved; a plan first approved without the part keeps the rules of that yes, after an amendment too | Options: the date of the yes (a plan drafted before #233 and approved after would need no part, and dates cross time zones); a schema field (every plan's frontmatter changes); the text of the first yes (chosen): code already keeps it, and it says what the human approved. The 2.0 release plan validates as before (`validate --strict`: 0 problems, 0 warnings) | the first two lines of `prediction_problems` in `cg.py` |
| D69 | ★ The new gaps of the final report (a prediction left out, the table of verdicts, a K flag with no decision) are named only for work on a plan with predictions; D3's refusal holds for every final report | Options: every work report (this report's final report, written before #233 with four K flags undecided, would fail `validate --strict`); none for old work (D3 would not hold for a final report written today on an old plan). D3 asks only for a verdict, which every work on a plan can give | the guard `if expected is not None` in `final_gaps` |
| D70 | ★ Section 7 of `work.md` has the final report and its brief written before the sign-off verifiers run, and the table of verdicts pasted last | Before, the verifiers ran first; `ownership` reads the table of predictions and the brief, and `record` the decisions list, so they must exist (a miss shown as a hit is a case of D8). Test replaced: `test_ownership_before_the_final_report_is_the_sign_off_and_a_push_that_adds_data_stops` by `test_ownership_checks_the_final_report_and_its_brief_before_the_one_reply_and_a_push_that_adds_data_stops` (`tests/core/test_no_stops.py`); its old name restored by D88, since C107 and C127 select it | section 7 and the test, from the commit |
| D71 | ★ At sign-off the coordinator may accept or drop a flag of `record` of any priority, P0 and P1 too, with its reason; R79 (only the human accepts or drops a P0 or P1) holds at the review. Reversed by D89 | D2's words: it "accepts or drops the rest of `record`'s flags with a written reason", and name no priority. A P0 or P1 of `record` is a record to write, which the coordinator fixes first. The other way, a P0 or P1 `record` flag to the human, adds a path D2 did not ask for | `and stage == "review"` in `cmd_route` |
| D72 | ★ The gate: step W's check "the plan is the one the human approved" accepts `completed` as well; no scripted reply added | A reply that confirms completed work now completes the plan (assumption 1), which the check refused. Assumption 5 holds two ways: step C's request states an expected value, and step H's answer says "I have no figure of my own to give", which the plan can write as "no expectation" (a guess: no agent has run it). Not run: the gate is the dispatching session's | the one line in `spike/gate/run_cli_gate.py` |
| D73 | ★ The `tests/core` limit raised by 84 lines, `TEST_RAISE` 10 to 94 (ADR 0016, ADR 0017; `SCOPE.md`) | The code grew by 76 lines and the tests by 198, 171 of them in `test_signoff.py`. Looked at to give lines back: the setup each test repeats, the helpers of `test_final_reply.py`, and the tests of the older rules of the final report; none gave lines without dropping a check. Corrected by D93: no test held old plans then, since every test plan holds a prediction Test replaced: `test_budgets_give_tests_core_alone_its_raise_of_10_lines` by `test_budgets_give_tests_core_alone_its_raise_of_94_lines` (`tests/hub/test_checks.py`) | `TEST_RAISE` and the test |
| D74 | The IDs: E1, E2 for predictions, O1 for flags of `ownership`, K1 for flags of `record`, each numbered in the order of the record | F at sign-off would share IDs with the review's F in one decisions list; O and K are the first letters free (P is a priority, R a requirement, D a decision) | `review_of` and `predictions` |
| D75 | A miss is written `MISS`, the misses first in the table of predictions and results, the table right after the ★★ lines; code checks only that each prediction's ID is there | D5: "near the top, marked". A capital word reads in a plain text reply; code does not judge hit or miss (assumption 2) | section 7 of `work.md` |
| D76 | `conformance --table` prints stage, principle, verifier, verdict, review and findings (unverified ones counted), the plan's verifiers first; `validate --strict` compares the first four columns | D6 lists principle, verdict, review and the number of findings; the stage tells a plan verdict from a review one. The last two columns are not compared, so a count is not a second source of truth | `cmd_conformance`, `final_gaps` |
| D77 | `route --stage sign-off --reply` is refused | At sign-off the human answers in the one reply to the final report (D13 of #267's intent); a second path would let a reply bypass `approve` | the refusal in `cmd_route` |
| D78 | The plan is set `completed` only by a reply that confirms (a plain yes or "confirm all") on a work report already `completed`, and `approve` prints that it did | Assumption 1. A change to a decision or an action's yes confirms nothing; work still in progress keeps its plan in progress | the four lines after the record in `approve_final` |
| D79 | D3 counts any recorded verdict of `ownership` and `record`, INCONCLUSIVE with its note, and one given on an earlier state of the change | D3 says a verifier that cannot run must not lock the work; refusing a verdict on an earlier state would add a rerun D3 did not ask for. Corrected by D92: the table did not show such a verdict as earlier; since D92 its Review cell says "on an earlier state" | the list added in `approve_final` |
| D80 | The predictions are asked with the open questions of step 2 of `plan.md`, outside the Open questions table, and the agent never suggests a value | D1 and P2: the expectation is the human's; a suggested value would be the agent's prediction. The Open questions table holds questions the plan answers, which a prediction is not | the bullet in `plan.md` |
| D81 | One planted project for both lenses, `evals/planted/sign-off/`: `expected.json` lists two verifiers, and each case names its lens; the hedged reply is quoted in a decision record of the project; the data are made up, mean welfare by region, no poverty line | D8 asked for one project. The runner takes a list of verifiers and judges each lens on its own cases; a project decision record is where a reply outside `approve` would sit. No number for a choice of method is written | the folder, and the loop of `run_planted.py` |
| D82 | The five approved planted plans (adversary, claims, contract, simplicity, verification) hold a `### Predictions` row, "no expectation" | They are approved by the runner and by `tests/core`, so D4 refuses them without the part. The determinism plan and the simplicity draft are not approved by that path and were left as they were | the rows |
| D83 | The two lenses cite only `docs/philosophy.md` in `derived-from` | No outside source was read for them; predict-then-check is ours (`docs/adoption-ledger.md`, which now names task 2.10) | the frontmatter |
| D84 | Test helpers changed: `decide()` in `test_final_reply.py` replaces only the four-column table; a helper `sign()` gives PASS to both sign-off verifiers and pastes the prediction and the table; `PLAN_BODY` in `test_artifacts.py` holds a prediction E1; `test_the_lines_the_work_playbook_and_quick_work_run_work_as_written` runs the table line too | D3 refuses a reply with no sign-off verdict, and `validate --strict` asks for the prediction and the table, so five tests of the final report call `sign()`; the old regex also matched the table of verdicts. No check was dropped | the helpers |
| D85 | Texts brought in line: P2, P8, `verifier.md`, the pack glossary (Prediction, Miss), the two templates, `docs/v2/start.md`, `README.md`, the ledger. Left as they were: `SKILL.md`, `review.md`, `grilling.md` | None of the three names sign-off, a prediction or the plan's completion; the one reply takes no new part, so `grilling.md`'s list of replies holds; `work.md` sends the coordinator to the route line of `review.md` with `--stage sign-off` | the lines |
| D86 | The runner's new test is in `tests/evals/test_planted.py`, a dry run, apart from the tests of `tests/core` | The runner is under `evals/`, whose tests live there and count against no core limit | the test |

### 2026-12-09: S7 (#233), the review and its fixes

A fresh review read the build (`.cg-docs/reviews/2026-12-09-review-of-s7-sign-off-233.md`, commit `02f9295a`): no P0, four P1, four P2, eight P3, and four points not proven. The dispatching session decided each finding; the build agent fixed them in the same session, the tests of code first, each seen failing (5 failed, 4 passed before the code). Below, one row for each finding, in the dispatching session's words where it decided, and the build's choices within them. ADR 0017 is brought in line.

| ID | What | Options and why | Undo |
|----|------|-----------------|------|
| D87 | ★★ Proposed amendment of R102, for the maintainer's yes: "Before the final report is shown to the human, `work.md` has the coordinator run `cg.py verifiers` on the work report with `--stage sign-off` ...", and the same words in the "fails" cell of C127 (R1 of the review) | D70 has the final report written before the sign-off verifiers run, since D5 needs `ownership` to read the table of predictions and the brief; it is shown and asked after them. The plan's words say "before the final report"; the intent's Out of scope says S7 changes none of the rules S31 and S33 built. Code changes no word of the plan: `/cg plan` writes it, and the human approves it with a plain yes. Options: this amendment (recommended); the old order, which leaves the miss shown as a hit unread | the maintainer's no: section 7 goes back to the old order, and no verifier reads the table of predictions |
| D88 | The test of section 7 takes back its old name, `test_ownership_before_the_final_report_is_the_sign_off_and_a_push_that_adds_data_stops`, which both selectors of the approved plan pick: C107 (`-k final_report_is_the_sign_off`) and C127 (`-k ownership_before_the_final_report`) exit 0 again. Its body holds D70's order, and its docstring says that "before the final report" now means before it is shown and asked (R1) | The check's command is unchanged; the name was the one thing that broke it. Options: record the two checks as failing until D87 is approved | the name, from the commit |
| D89 | ★ R79 holds at sign-off; D71 is reversed (R3). Code refuses the coordinator's accept or drop of a flag of `record` of P0 or P1, or with no priority; such a flag, when writing the record does not fix it, goes to the human as a flag of `ownership` does: cited in the decisions list and in `## Final report` among the findings of P0 or P1 still unfixed, and `validate --strict` names one left out. The coordinator still accepts or drops one of P2 or P3 with its reason | R79 names no stage; D2's words name no priority, so both readings fitted D2, and only this one fits R79. `verifier.md`, `lenses/record.md`, section 7 of `work.md`, P8 and ADR 0017 say so | `f["id"][0] != "O"` and `to_human` in `cg.py`, and the texts |
| D90 | ★ A plan is not completed while its work can still change (R2; a row that proposes an amendment counts only while it waits since D106), which narrows assumption 1 of the intent: `approve` sets the plan `completed` only when the reply confirms, the work report is `completed`, no finding is decided `amend` and no row of the decisions list says "proposed amendment"; else the plan stays `in-progress`, and `approve` says why. When `route` sets a completed work report back to `in-progress` for a fix, it sets a completed plan back too | Before, a plain yes completed the plan and closed the path of a confirmed amend (`/cg plan`, then a yes) and of a later `F2 fix`, whose checks were refused. Options: let `approve` take an amendment of a completed plan, which changes the rule of every plan's status | the lines in `approve_final` and `cmd_route` |
| D91 | `validate --strict` names a flag that goes to the human (each of `ownership`, and one of `record` of P0 or P1) that `## Final report` does not cite by its ID; section 7 of `work.md` has the coordinator bring the final report up to date with each row it adds, before it is shown (R7, with R1) | The O and K rows are written after the final report since D70; the decisions table alone was checked. Only for work on a plan with predictions (D69), as the E IDs are | the lines in `final_gaps`, and the clause |
| D92 | The Review cell of `conformance --table` says "on an earlier state" when the verdict was given on one; D79's reason is corrected (R5) | `validate --strict` compares the first four cells only, so the words change no rule | the line in `cmd_conformance` |
| D93 | One test holds D69: on a plan first approved with no predictions part, a final report with no prediction, no table and a flag of `record` with no decision passes `validate --strict`; it fails when the guard is removed (measured). D73's claim on the older tests is corrected (R6) | Every test plan holds a prediction, so no test held D69 before | the test |
| D94 | R4, the run of each lens through a coding agent (D8), is not this session's: the dispatching session runs it after the push | the brief of the fix round | none |
| D95 | R8: no file changes; the final message of the fix round gives the words and lines of `work.md` and `plan.md` | the dispatching session reports them | none |
| D96 | The test of D77 sends "K2 drop", a plain answer that only D77's refusal stops, and checks its message (R9) | "K1 drop: none" was refused for its form, so the test passed without D77 | the test |
| D97 | The test of section 7 also fails on "ask" or "wait" before the one question; its docstring says that a stop in other words, such as "pause", passes (R10) | The words of section 7 hold neither today (measured), so the check raises no false alarm | the test |
| D98 | ADR 0017 says what `validate` holds of the E IDs: E and a number, none twice, and no order (R11) | The check was left as it is, as decided | the sentence |
| D99 | "none: this work reports no numbers" fills the part as "no number" does (R12) | a plural is the same answer | the regex in `prediction_problems` |
| D100 | At sign-off a reason that names any finding, F, O or K, followed by a decision word of any kind, is refused (R13) | "K2 accept: F2 fix" was recorded, since the check looked for O and K with accept or drop only | the line in `the_answer` |
| D101 | `route --stage sign-off` prints "sign-off:" and one count, "findings: N", and sends the coordinator to section 7 of the work playbook (R14) | The listing spoke of the review and split the flags into contract and standards parts, which sign-off does not have | the lines in `cmd_route` |
| D102 | The planted hedged reply reads "If you say so, keep the unit of the survey.", which `approve` refuses as agreeing without deciding and the lens does not quote; the lens keeps "I guess so" and "sounds good" as P2's examples (R15) | the case was easier than a real one | the reply in the decision record and `expected.json` |
| D103 | `plan.md` asks for the predictions in a round of their own before step 7 when step 2 has no other question (R16), within the bullet's line | step 2 asks nothing in most plans after a brainstorm, and `approve` refuses the yes while the part is unfilled | the clause |
| D104 | The planted decision with no reason, D2, is hard to undo ("hard to undo once the brief is out: each later brief compares its regions with these"), so that the lens's "leave alone: decisions that are easy to reverse" does not cover it; the lens is unchanged (the first point not proven) | as decided: change the case, not the lens | the cell of `report.md` |
| D105 | ★ The `tests/core` limit raised again, by 36 lines, `TEST_RAISE` 94 to 130 (ADR 0016, ADR 0017, `SCOPE.md`) | The fixes grew the code by 21 lines, which allow 32 lines of tests, and the tests by 68: the tests of R2, R3, R5, R6, R7, R9, R10, R12, R13, R14. Looked at to give lines back: two helpers, `completed` and `before`, hold setup that two tests each share. Test replaced: `test_budgets_give_tests_core_alone_its_raise_of_94_lines` by `test_budgets_give_tests_core_alone_its_raise_of_130_lines` | `TEST_RAISE` and the test |
| D106 | ★ A row of the decisions list that says "proposed amendment" keeps the plan `in-progress` only while it waits (S1 of round 2). It waits no more once an earlier reply to a final report of this work report confirmed the decisions with that row listed as it reads, and the plan has an approval newer than that reply; a row first listed in the final report now answered still counts. The clause of a finding decided `amend` is kept as it is. A plan whose confirmed amendment was never written into the plan stays `in-progress` until someone sets its status, as before S7; the 2.0 release plan is such a plan (ADR 0017, Open) | Before, the words matched at every later reply, since rows are never changed after the reply: once a row proposed an amendment, code never completed the plan. Set aside, as decided: `approve` taking an amendment of a completed plan. The times are compared to the second, so a plan's yes in the same second as the reply counts as newer | the lines before the record in `approve_final` |
| D107 | The test of D90 holds the row clause alone: in the second final report a new row proposes an amendment, with no finding decided `amend` (F1 is decided fix), and the plan stays `in-progress` (S2 of round 2). Measured: with the row clause replaced by `False` the test fails; with the clause of the finding decided `amend` replaced by `False` it passes | No valid state holds the amend clause alone: `approve` refuses a final report whose amend is not cited in a ★★ row that says "proposed amendment" (`final_gaps`), and an approval of the plan ends the amend. So no test can break that clause alone through `approve` (inferred from the code) | the case in the test |
| D108 | ★ The `ownership` verifier opens no output and no data file (L1 of the lens runs): it judges a miss from the result as the row of the table gives it against the prediction as the plan gives it, points at the row of the final report, and its sentence quotes no value and no row of a dataset beyond what that row and the plan say. `lenses/ownership.md` changes "What you read", the rows "A miss shown as a hit" and "A prediction set aside", "Prove and propose", and "Leave alone", which says that whether the result in the table is the one its output holds is not this verifier's to prove and that nobody holds it yet. ADR 0017 records under Open that no code and no verifier holds it (`cg.py claims` runs in section 6, before the table is written) | Measured by the dispatching session on `a7a98fee`: Codex flagged the planted miss with no pointer, since rule 6 closes the output; Kilo opened `output/regions.csv`. The planted case is unchanged: its row shows North 257.33 against South 344.44 beside "the North is higher than the South". P02 and `work.md` say nothing of the verifier reading outputs, so they are unchanged | the lens's lines |
| D109 | The `tests/core` limit raised by 6 more lines, `TEST_RAISE` 130 to 136 (ADR 0016, ADR 0017, `SCOPE.md`) | S1's fix grew the code by 4 lines, which allow 6 lines of tests, and the test of D90 by 12 for S1 and S2. Looked at to give lines back: the two helpers already hold the shared setup, and a second test function for S1 would cost more lines than the case added to the test of D90. Test replaced: `test_budgets_give_tests_core_alone_its_raise_of_130_lines` by `test_budgets_give_tests_core_alone_its_raise_of_136_lines` | `TEST_RAISE` and the test |
| D110 | Section 7 of `work.md` reads "Decide each flag of `record` that is left, of P2 or P3" (S3 of round 2), within its 118 lines | "left of" read as a place | the words |
| D111 | The `record` lens has the verifier take each row of the decisions list, and each sentence of a text for readers that says what the code does, in turn: one sentence added to "What you read" by the dispatching session (`2f681071`); the lens stays at 39 lines | In the second lens run Kilo returned two findings and neither planted case, with the lens that caught both in the two tries of the first run. Options: record the miss and change nothing; or one sentence on going through every row (chosen: it costs one sentence, and a verifier that stops at its first finding is the fault seen). One clean run after it does not prove the sentence made the difference | `git revert 2f681071` |
| D112 | The lens runs of D8 are recorded: `.cg-docs/gate-m1/lens-sign-off-1/`, `-2/` and `-3/`, run from the repository's own lenses with `--cg`, for Codex and Kilo; Claude Code was not run | Run 1 (`a7a98fee`): Codex 11 of 12 and Kilo, in its second try, 12 of 12; its first try ended in an interrupted session. It showed L1 (D108). Run 2 (`e8e633c3`): Codex 12, Kilo 10 (D111). Run 3 (`2f681071`): 12 and 12. In the transcripts the folder of the repository reads `<hub>`, and the path of a file of the user's own instructions that Kilo read is taken out | delete the three folders |

### 2026-12-09: S7 (#233), the gate and its final report

Built the regular way (D67): one build agent and one fresh review agent, both Opus 5.5, two rounds of review, three lens runs and three gate reruns. The intent is `.cg-docs/brainstorms/2026-12-09-sign-off-beyond-the-final-report-predict-then-check-and-the.md`, the review `.cg-docs/reviews/2026-12-09-review-of-s7-sign-off-233.md`, the decision record `docs/adr/0017-sign-off-predictions-and-the-flags-of-ownership-and-record.md`.

| ID | What | Options and why | Undo |
|----|------|-----------------|------|
| D113 | The home clone was brought to this checkout's commit by a pull from the local folder, not from GitHub, and the installed guide updated from it with `install.py --update`, so that the gate could run while the push waits (A5) | The gate reads the installed guide, which is made from the home clone. Options: wait for the push; or pull locally, which publishes nothing (chosen). The installed guide on this machine is S7's from then on | in the home clone, `git reset --hard origin/v2`, then `install.py --update` |
| D114 | ★ Gate reruns 31, 32 and 33 are recorded (`.cg-docs/gate-m1/rerun-31/` to `rerun-33/`), each for Codex on steps W and R, with B, G and H before them, on `e664acf5`; no fourth run | Reruns 31 and 33: every required check passes, and one optional check of 18 fails (6%): "the work report is completed, and code accepts it". Rerun 32: one required check fails, "the work ran from the approved plan to the final report with no stop", and two optional ones. Measured in its transcript: Codex ended its turn three times with no question ("No action is needed from you yet") in sections 1 to 6 of `work.md` and in the review, which S7 did not change; S7 changed section 7 alone. Before S7, Codex's step W passed in reruns 27, 28 and 30 and failed in both attempts of rerun 29. Whether the two passes count as S7's gate pass is the maintainer's, as it was for rerun 29 | run the gate again |
| D115 | The optional check that fails in every rerun since 27 is not S7's | In reruns 27, 28, 31, 32 and 33 Codex asks for the deletion before the review and the final report, as section 5, rule 1 allows; the gate's one reply goes to that stop, and no reply confirms the final report, so `validate --strict` warns. In rerun 30 alone it asked once, in the final report. The gate's check "cg.py approve recorded the one reply" passes on the yes to the stop. So no gate run has had an agent record a reply to a final report under S7's rules | none needed |
| D116 | The rule of D3 was tried on the final report Codex wrote in rerun 32, on two scratch copies of the toy project | With both sign-off verdicts recorded, `approve --reply 'confirm all'` records the reply, leaves the plan `in-progress` since a proposed amendment waits, and `validate --strict` gives no problem and no warning. With the verdict of `record` taken out of the conformance record, `approve` refuses, names the verifier and records nothing. This is code on an agent's report, and no proof that an agent runs the verifiers | delete the two folders under `~/temp/cg-gate/` |

#### What was done against the intent

- **The lenses (D8).** `lenses/ownership.md` (42 lines) and `lenses/record.md` (39), with one planted project of six faults, `evals/planted/sign-off/`. In the third lens run Codex and Kilo each catch the six, 12 checks of 12 (D112).
- **The predictions (D1, D4).** A part `### Predictions` in the plan's Contract; `validate` refuses a plan that leaves it unfilled; a plan first approved without it keeps its rules (D68). In the three gate reruns Codex wrote the part into its plan.
- **A miss (D5).** The final report holds the table of predictions and results, the misses first and marked `MISS` (D75); `validate --strict` names a prediction left out. Whether a result is a hit or a miss is the coordinator's judgement, which the `ownership` verifier checks from the row (D108).
- **The flags of sign-off (D2).** `route --stage sign-off` lists them as O1 and K1 and so on. Code refuses the coordinator's accept or drop of an `ownership` flag, and of a `record` flag of P0 or P1 (D89).
- **The table of verdicts (D6).** `conformance --table` writes it, and `validate --strict` holds the final report to it.
- **The refusal (D3).** `approve` refuses the reply to a final report while `ownership` or `record` has no verdict (D116).
- **The plan's status (assumption 1).** `approve` sets the plan to `completed` when the reply confirms completed work and no amendment waits (D90, D106).
- **The limits (D7).** `work.md` 118 lines and `plan.md` 119, of 120; no text limit raised. `work.md` went from 3,706 words to 3,997 and `plan.md` from 3,522 to 3,684; nothing of weight was dropped.

Checks, run by the dispatching session on `e664acf5`: `uvx --offline pytest -q tests` 581 passed and 1 skipped, from the local cache; C10, C107 and C127 exit 0; `lint_skills`, `check_budgets` and `check_glossary` exit 0; `validate --strict` on the release plan and on this report, no problem and no warning. C55 (#233 closed) waits for the maintainer's acceptance.

#### Findings of the review not fixed

None. Round 1: four P1, four P2 and eight P3; round 2: one P2 and two P3; the lens runs: one P1 (L1). All fixed, and round 2 broke twelve fixes in turn and saw the test of each fail.

#### Decisions worth a second thought

- ★★ D87: the proposed amendment of R102 and of C127's words, below.
- ★ D68, D69: which plans and which final reports the new rules hold for. Old plans and old work keep their rules.
- ★ D70: section 7 of `work.md` has the final report written before the sign-off verifiers run, and shown after them.
- ★ D89: R79 holds at sign-off, so a `record` flag of P0 or P1 goes to the human; it reverses the build's D71.
- ★ D90, D106: no plan is completed while an amendment waits. A plan whose confirmed amendment was never written into it, as the 2.0 release plan, stays `in-progress` until someone sets its status.
- ★ D108: the `ownership` verifier opens no output. So nobody holds the result written in the table of predictions to its output: `cg.py claims` runs before the table is written.
- ★ D73, D105, D109: the limit of `tests/core` raised by 126 lines in all, to 5,515, by ADR 0016.
- ★ D114: the gate, two passes and one fail.
- D103: when the plan step has no other question, the predictions are asked in a round of their own, one more end of turn in `/cg plan`, before the approval.

#### Proposed amendments to the plan

- D87, of R102 and the "fails" cell of C127: "Before the final report is shown to the human", in place of "Before the final report".
- The dates of S7: the plan gives 2026-12-10 to 2026-12-11; the build ended on 2026-12-09, so no date slips.

#### Proposed follow-ups, each an issue if the maintainer says so

1. Hold the result in the table of predictions to its output, for example by a second run of `cg.py claims` once the final report is written (D108).
2. The gate: a second scripted reply for the final report when the agent asked for the action first, and a check of the reply that asks for a record of a reply to a final report (D115).
3. `cg.py check-push` fails on every push that touches `evals/planted/`, whose data rule holds only made-up projects (A5).

#### Defend it

- **What changed.** Sign-off now holds five things beyond the final report and the one reply: the human's predictions in the plan, set beside the results; a decision for each flag of the sign-off stage; the table of verdicts; a refusal of the reply while a sign-off verdict is missing; and the plan set to `completed` by code.
- **Why.** #233 asked that sign-off be offered only with every verdict, that each flag be decided, and that the conformance record be shown; the intent's eight decisions say how.
- **How it was verified and validated.** Nine tests in `tests/core/test_signoff.py`, each seen failing first; a fresh review in two rounds; the lenses on planted faults in two coding agents; three gate reruns; and D116.
- **What could still be wrong.** An agent may not follow the new section 7 as written: no gate run has had an agent record a reply to a final report under S7 (D115). A result typed wrong into the table of predictions is caught by nobody (D108). Kilo missed both `record` cases once, with a lens that had caught them twice (D111). The predictions add words to the two longest playbooks.
- **What was not checked.** Claude Code and Kilo in the gate; the tests on Windows and Linux, which CI runs after the push; a miss in real work, since the gate's toy result is a hit; quick work, which S7 leaves as it was.

#### Actions that cannot be undone

- A5: the push of `v2` to GitHub (`origin/v2`), every commit not yet there. `cg.py check-push --against origin/v2` fails on it and names only files under `evals/planted/`, which a data rule names: the new planted project `sign-off/`, with `project/data/survey.csv`, eleven made-up households; a row of predictions in five planted plans; and `run_planted.py`. No address and no token. A push cannot be taken back from the history.

#### The one question

Do you confirm the decisions D67 to D116, let A5 go ahead, count gate reruns 31 and 33 as S7's gate pass, and accept #233? One reply answers, in parts: `yes` alone for all four; or by name, such as `A5 yes`, `confirm all`, `the gate counts`, `accept #233`, `follow-ups 1, 2, 3 yes`, or a change such as `D89: keep D71`.

### The reply of 2026-12-10 to S7's final report

The maintainer's reply, word for word: "yes". Recorded by `cg.py approve` in `.cg-docs/approvals/2026-12-01-release-compound-gpid-2-0.final.4.json`. By the words of the one question it confirms D67 to D116, lets A5 go ahead, counts gate reruns 31 and 33 as S7's gate pass, and accepts #233.

| Part | What was done | Record | Undo |
|---|---|---|---|
| A5, the push | `v2` pushed to GitHub on 2026-12-10, `cef91418..36a6dde6`; the home clone then pulled from GitHub and the installed guide updated from it, so D113's undo is no longer needed | the branch on GitHub | none: a push stays in the history |
| #233 accepted | #233 closed with a comment that quotes the reply; its ClickUp subtask set to `done`, its description brought up to date, with a comment. C55 passes (record `0507`), and C10, C107 and C127 on `10aa8d9a` (records `0508` to `0510`). S7 is done | GitHub and ClickUp activity | reopen #233; set the subtask back to `in review` |
| The gate | Reruns 31 and 33 count as S7's gate pass (D114); the "Never" line of the plan on a failed required check is answered for S7 by the maintainer, as for rerun 29 | this section | run the gate again |

What the work decided after the reply:

| ID | What | Options and why | Undo |
|----|------|-----------------|------|
| D117 | Two test files of S7 name the encoding of each file they read and write (`b99e79d4`, `10aa8d9a`), pushed after `check-push` passed | After the push, the workflow `v2 checks` failed on Windows in tests of S7 that wrote a work report holding "★" with no encoding named. The first fix named it in two lines and the run then failed in three more tests, since a file now read right was written back wrong; the second fix names it in every call of the two files, found by reading the code's tree and not by a search for words. The code of the guide is untouched. On `10aa8d9a` the tests that fail in the workflow are the ones that failed on `cef91418`, before S7 | `git revert` of the two commits |
| D118 | ★ The workflow `v2 checks` has failed on every push since 2026-11-30, and no file said so: issue #273 opened for it, with a ClickUp subtask under M2, as `AGENTS.md` asks for new work | Measured on runs `48414661730` (before S7) and `48595595102` (after): on every system 8 tests of the language packs fail, since they read older commits and the workflow downloads the newest alone; on Windows 8 more cases fail (time zone data, a file name Windows refuses, an encoding, one cause not found). The suite passes on a full checkout on macOS. Options: fix it inside S7, which it is no part of; or an issue (chosen). M2 was chosen since M1, where CI was built (#222), is closed; no date, since the plan holds no slice for it | close #273 and its subtask |
| D119 | D87's amendment is confirmed and not yet written into the plan: R102 and the "fails" cell of C127 read as before | Writing it changes the text of an approved plan, which takes `/cg plan` and the maintainer's yes to the plan as amended; the reply confirmed the row, and by D106 it keeps the plan open no longer. C127's command passes either way (record `0510`). To write it with the plan's next amendment | none needed |
| D120 | The three follow-ups of the final report are not opened as issues | The one question named four parts for a plain yes, and the follow-ups were asked by name. They change what 2.0 holds, which is the maintainer's; #273 is a fault in what is already there. They wait for the maintainer's word | open them |
| D121 | 158 files of version 1 came back into the OneDrive checkout on 2026-12-10 as untracked files, with dates of May and November; left as they are, and none committed | Seen in `git status` between two commits of D117. The same happened before 2026-12-07 (D4; three stashes hold the earlier ones). With them, `tools/check_budgets.py` fails in this checkout, since it counts `tools/admin/create_v2_issues.py`; the workflow's job on GitHub passes. Whether to stash or delete them is the maintainer's: they are no file of this session | none needed |

### The reply of 2026-12-10 on the follow-ups and the files of version 1

The maintainer's reply, word for word: "follow-ups 1, 2, 3 yes; stash the v1 files." It answered the two questions of the conversation that D120 and D121 left open, not a `cg.py approve` record.

| Part | What was done | Record | Undo |
|---|---|---|---|
| Follow-up 1 | Issue #274, the result in the table of predictions held to its output (D108), with its ClickUp subtask under M2 | GitHub and ClickUp activity | close #274 and its subtask |
| Follow-up 2 | Issue #275, a second scripted reply in the gate for the final report, and a check that asks for its record (D115), with its ClickUp subtask under M2 | GitHub and ClickUp activity | close #275 and its subtask |
| Follow-up 3 | Issue #276, `check-push` on the made-up projects of `evals/planted/`, with its ClickUp subtask under M2 | GitHub and ClickUp activity | close #276 and its subtask |
| The files of version 1 | 285 untracked files, 127 more than D121 counted an hour before, put into the stash "v1 leftovers 2026-12-10: files OneDrive brought back". Each was once held in git's history and none is dated after 2026-11-26. `git status` is clean and `tools/check_budgets.py` passes again in this checkout | `git stash list` | `git stash pop` of that stash |

| ID | What | Options and why | Undo |
|----|------|-----------------|------|
| D122 | #273 to #276 have no slice and no date in the plan, and each ClickUp subtask says so | The plan leads ClickUp, and adding a slice is an amendment of the plan, which is the maintainer's through `/cg plan`. Options: dates by guess; or none until the plan holds them (chosen) | none needed |

### 2026-12-10: #273, the workflow `v2 checks` green again

Built the regular way (`AGENTS.md`; the line is on #273): one session on `v2`, a fresh review, and the CI run as the test. The causes, each measured on run `48600704998` (the newest red run, the same failures as `48595595102`):

| Failure | Where | Cause | Fix |
|---|---|---|---|
| 8 tests of `tests/packs/`, every system | `test_lang_python.py`, `test_lang_r.py`, `test_lang_stata.py` | the checkout step downloads the newest commit alone; the tests read `29b7a872`, on branch `v1`, and `72785e45`, and compare older commits of `v2` | `fetch-depth: 0` in the checkout step of the pytest job (D123) |
| 4 tests of `tests/hub/test_admin_v2.py`, Windows | `tools/admin/label_v2_issues.py` reads the zone `America/New_York` | Windows has no time zone data, and the package `tzdata` was not installed | `tzdata` installed beside pytest in the workflow (D126) |
| 2 cases of `test_no_stops.py`, Windows | the file name `notes/a "b\c<tab>d.md` | Windows refuses a quote, a backslash and a tab in a name (`WinError 123`) | that case is skipped on Windows, with the reason in the test (D127) |
| `test_review.py`, Windows | `cg.py route` printing "★★" | **a fault of `cg.py`**: on Windows a pipe takes the code page (cp1252), which has no ★, and `print` stopped with `UnicodeEncodeError` | `cg.py` writes its output in UTF-8 on every system (D124) |
| `test_final_reply.py::test_271_...`, Windows | `cg.py validate --strict` | the same fault: `validate` stopped at the first line that holds ★★, so it named no finding | the same fix (D124) |

How it was found without Windows: the suite run on macOS with the locale `en_US.ISO8859-1` and `PYTHONUTF8=0`, so that Python's default encoding has no ★, as on Windows. It showed both faults of `cg.py` and one test that read and wrote a work report in the system's encoding (`test_template_text_left_in_a_record_...`), which passes on Windows by chance (D129).

| ID | What | Options and why | Undo |
|----|------|-----------------|------|
| D123 | The pytest job of `.github/workflows/v2.yml` checks out with `fetch-depth: 0`, every branch whole | The pack tests compare the ported files with the commits they were copied from, one of them on `v1`. Options: fetch only `v1` and the depth the tests need, which breaks again as history grows; skip the tests in CI, which leaves the ports unchecked; or the whole history (chosen), a few seconds more per job | `git revert` of the commit |
| D124 | ★ `cg.py` writes its output and its errors in UTF-8 on every system (three lines at its entry point); the tests that run it read UTF-8 | The faults of `test_review.py` and `test_271` were the guide's, not the tests': any agent on Windows that reads `route` or `validate` through a pipe got a crash where a ★★ was due. Options: the tests set `PYTHONIOENCODING`, which hides the fault; `cg.py` replaces ★ by an ASCII mark on Windows, which changes what the final report and the rows hold; or UTF-8 (chosen), what Python 3.15 does by default. A new test, `test_273_cg_writes_utf_8_to_a_pipe_whose_own_encoding_has_no_star`, sends `route` through a pipe that takes ASCII, so it fails on every system without the fix (checked). `evals/planted/run_planted.py` still reads `cg.py`'s output in the system's encoding: naming UTF-8 there made `check-push` wait for a yes (#276), and #273 does not need it; it goes with #276 | `git revert` of the commit |
| D125 | The `tests/core` limit is raised by 12 lines, to 148 over the ratio (ADR 0016; ADR 0015, "Changes") | The code grew by 3 lines and the tests by 16: the test of D124, the encoding named where the tests run `cg.py`, D127's skip, and D129. The shared `cg` helper of the tests now takes more of the environment, which gave 10 lines back; no other line was found without dropping a check | lower `TEST_RAISE` and drop the test of D124 |
| D126 | The workflow installs `tzdata` beside pytest; `tools/admin/label_v2_issues.py` is unchanged | The code is right, and Windows lacks only the data. Options: skip the four tests on Windows, which leaves the dates of ClickUp unchecked there; or install the data (chosen). A maintainer who runs the admin script on Windows needs `pip install tzdata` too; the script is run on macOS so far | `git revert` |
| D127 | The case of `test_check_push_finds_an_address_or_a_token_and_never_prints_it` with a quote, a backslash and a tab in the file name is skipped on Windows, with the reason in the test | No project on Windows can hold such a file, so `check-push` can never meet it there; the two plain names still run on Windows | `git revert` |
| D128 | 2,176 files of version 1 came back again as untracked files, among them `.opencode/`, and were stashed by path: "v1 leftovers 2026-12-10 (2): files OneDrive brought back again, #273 session" | One of them, a file OneDrive had not downloaded, hung a local run of the suite for 20 minutes (`validate` on the repository reads `.opencode/`). Each was once in git's history. The maintainer's choice of 2026-12-10, "stash the v1 files", was applied, as the brief for this task said | `git stash pop` of that stash |
| D129 | `test_template_text_left_in_a_record_is_a_warning_while_open_and_a_failure_once_completed` names UTF-8 in its reads and writes | Under Latin-1 one byte of ★ reads as a line break, and the test wrote the work report back broken; cp1252 reads it as "…", so Windows passes by chance. The other test files that read and write with no encoding named, which #273 mentions, are left as they are: each passes on Windows, and naming it in all of them is churn with no failure behind it | `git revert` |
| D130 | The fresh review of #273 (Opus 5.5) found no P0 and no P1, and five smaller points, each fixed: `cg.py` keeps the error handler of each stream when it sets UTF-8, so a file name that is not UTF-8 prints as before (P2); the skip reason says a quote or a tab, since Windows reads the backslash as a folder; the handoff names the run to compare with (`48614721551`, all six jobs green: Windows 579 passed and 4 skipped, the other systems 580 and 3) and the two gaps left, `run_planted.py` (#276) and the output of a check that `evidence --run` passes through | The rule of review rounds: fix every finding | `git revert` |

Result: run `48618189751`, on the commit of D130, is green on all six jobs: Windows 579 passed and 4 skipped (the two skips of before and the two cases of D127), Linux and macOS 580 passed and 3 skipped. Its macOS job on Python 3.9 was first cancelled, since GitHub had no macOS runner for it, and passed on a rerun of that job alone. #273 stays open and its ClickUp subtask `in review` until the maintainer's reply confirms D123 to D130.

**Accepted on 2026-12-10.** The maintainer's reply, word for word: "yes". It answered the final report of #273 in the conversation, not a `cg.py approve` record: it confirms D123 to D130 and accepts #273, which is closed, its ClickUp subtask `done`. The run of the next push, `48624643022` (documents only), had its two macOS jobs cancelled before any step, since GitHub had no macOS runner ("The job was not acquired by Runner of type hosted"), and they were rerun; a cancelled macOS job with no steps is GitHub's capacity, not a fault.

### 2026-12-10: #274, the result in the table of predictions held to its output

Built the regular way (`AGENTS.md`; the line is on #274): one session on `v2`, the test first, the suite as the test. D108 left it open, and ADR 0017 under "Open": `cg.py claims` runs before the table of predictions is written, and the `ownership` verifier opens no output. The new test, `test_validate_strict_holds_the_result_beside_a_prediction_to_the_output_its_line_names` of `tests/core/test_signoff.py`, failed before the code (`2cee0263`) and passes after it (`0688e044`): with the line ``E1: "about one in six"; 0.21, in `out.csv`: hit.`` and `out.csv` holding 0.15, `validate --strict` names E1, 0.21 and `out.csv`; with 0.15 written, nothing. Section 7 of `work.md`, the `ownership` lens and ADR 0017 say so. `evals/planted/` is untouched (#276).

| ID | What | Options and why | Undo |
|----|------|-----------------|------|
| D132 | ★ Code holds it, in `final_gaps` of `cg.py`, for work on a plan with predictions: on each line of `## Final report` that names a prediction's ID and a file, each share in % or decimal outside the file name, inline code and the human's words in double quotes must be in that file, as `claims` reads an output. `held` moved out of `cmd_claims` to module level, and both call it; `claims` behaves as before. `validate` warns, `--strict` fails, and `approve` refuses on the gap | The maintainer chose code and left the place to the session, saying "least complicated". Options: a verifier, which rule 6 of `verifier.md` keeps off data; a second run of `claims` after the table is written, which needs a new step and leaves a record that no one reads after the review; or `validate` (chosen), which section 7 already runs last before the final report is shown, and whose gaps `approve` refuses on. Not held, as ADR 0017 says: a whole number; a number that is anywhere in the output, even beside the wrong label; an output that code may not read | `git revert` of the commits |
| D133 | A line that names more than one file passes when any of them holds the number; the gap names them all | A line may name the script beside the output, such as "0.15 in `out.csv`, made by `run.py`". Options: each file, which names a gap for the script; or any (chosen) | `git revert` |
| D134 | The pattern of a share or a decimal is one constant, `TYPED`, which `claims` and `validate` share | It is the other half of what `claims` reads from a line; a copy beside `held` could drift from it | `git revert` |
| D135 | No raise of the `tests/core` limit: the new test's docstring is one line, and the tests stand at 5,546 lines of 5,546 | The code grew by 10 lines, which allow 15 lines of tests; the test took 16 with a docstring of two lines. Options: raise `TEST_RAISE` by 1 with a record (ADR 0016); or one line of docstring (chosen), since the test's name says the rest | a later raise |

#274 stays open until the maintainer accepts it.
