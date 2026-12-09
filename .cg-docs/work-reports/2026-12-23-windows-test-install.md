---
type: work-report
schema: 2
title: "Windows test install (S16, #263)"
date: 2026-12-23
status: completed
size: quick
plan: 
---

# Windows test install (S16, #263)

## Asked

The maintainer, on 2026-12-08: "should we commit and push before I initiatie the work on 263 in the Windows computer? what branch shoudl I work on there?"

Restated: slice S16 of the 2.0 release plan (`.cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md`, R60, C85, C25). The maintainer installs Compound GPID on a World Bank Windows machine from `docs/v2/start.md` alone, running each step of `.cg-docs/windows-install-checklist.md` through `cg.py evidence` with this file as `--report`, then commits the records and pushes them to a branch of their own, `s16-windows`, which the coordinator merges into `v2` on the Mac (decision D65 of the release work report). This report is made on the Mac beforehand, with its tier record, as step 2 of the checklist's "Before you start" asks. It is separate work, not tied to the plan by `plan:`, since `cg.py new` refuses a second unfinished work report on that plan (decision D57 of the release work report); its result goes back to the release work report, which holds S16.

## Risk

`tier`, 2026-12-08 (record `0001`): low.

- `number`: no. The install computes no estimate and changes no value.
- `personal`: no. The records hold exit codes, digests and counts; the checklist asks for no path that holds a login.
- `irreversible`: no. The records are pushed to the branch `s16-windows`, made for this run alone, and merged into `v2` on the Mac; a revert undoes the merge, and the branch can be deleted.
- `interface`: no. Nothing a user types or sees changes; the run reads `docs/v2/start.md` as it is.
- `choice`: no. The checklist fixes every step.
- `no-check`: no. C85 and C25 of the plan are the checks, run after the records are pushed.

## Changed

| File | What changed and why |
|---|---|
| `.cg-docs/evidence/2026-12-23-windows-test-install/0002` to `0015` | The records of the run on the Windows machine, 2026-12-08 and 2026-12-09, pushed to `s16-windows` (`a8d2c527`, `28cb70de`) and merged into `v2` on the Mac (`3151038e`) |
| `.cg-docs/evidence/2026-12-23-windows-test-install/0016` | C85 run on the Mac after the merge |
| `.cg-docs/windows-install-checklist.md` | Step 8 and the last block push to `s16-windows`, never to `v2`; the last block no longer pulls (D65 of the release work report, `dc4969da`) |
| `packs/core/cg/scripts/cg.py`, `tests/core/test_work.py` | A command starts on Windows through `cmd /s /c`, after step 1 failed on 2026-12-08 (D66 of the release work report, `2c7b049b`) |
| this file | The result of the run |

## Checks

| Check | What a failure of it would show, and what it does not look at |
|---|---|
| C85 | A step of the checklist or a command of `docs/v2/start.md` with no record, or whose newest record exited other than 0, or a first step that is not `cmd /c ver`. It passes: 6 steps and 7 page commands (record `0016` here, `0504` in the release work report). It does not look at what the install printed, only at exit codes |
| C25 | #263 still open. It fails until the maintainer accepts S16 and the issue is closed |

## Evidence

Code records each run of a check: its command, its exit code, its verdict, a digest of what it printed and the commit. `cg.py evidence` with this file as `--report` lists the records. They hold digests and counts and never data, and this file holds no data either.

- Digest of each output file the change produced or moved: no output moved.
- Validation, for a number: no number changed.

Step 1 failed once, on 2026-12-08 (record `0002`, exit 1: cmd ran `ver"`), and passed after the fix (record `0003`). C85 reads the newest record of each step. The doctor run by the install and by the update reported `ok` on every line, as the Windows session reported.

## Self-review

| Principle | Verdict | Finding, with file and line |
|---|---|---|
| P3 Deterministic by default | PASS | none |
| P4 Prove it works | PASS | none: the steps ran on Windows (step 1 exits 0 only there) and C85 holds every one to its record |
| P6 Smallest change | PASS | none: the fix of D66 is one helper used by the three places that start a command |

review-mode: self-review

## Not checked

What the install printed: the records keep a digest of it, not the text, and C85 reads exit codes. The Windows session read it and reported the notes below.

## Noticed but not touching

Notes the install printed on the Windows machine, left to the maintainer: version 1 is still installed there in two folders, with the install's suggestion to remove each with its `install.ps1 -Uninstall`; the Kilo settings there still hold a permission entry that names the version 1 folder; and the economist profile skipped two packs not in the hub yet, `research` (S20, #240, in 2.0) and `writing-wb` (#241, after 2.0).

## Decisions

Each choice the work made alone, and each action it took outside its files, with how to undo it. D1, D2 and so on number the decisions; A1, A2 and so on number the actions that cannot be undone, in the order of the `tier` records that stop for them, and each A row names its record. A row cites by its ID (F1, O1) or its pointer each finding of the review that `route` decided, each P0 or P1 finding still unfixed and each finding of the `ownership` verdict. A row that cites a finding decided `amend` or `dispute` has ★★ at the start of its "Decision or action" cell, and an `amend`'s says that it is a proposed amendment. Change no row after the human's reply: it holds for the list as it then read.

| ID | Decision or action | The options, and the choice with its reason | How to undo it |
|---|---|---|---|
| D1 | `s16-windows` merged into `v2` with a merge commit (`3151038e`), after a look that it adds only the 14 record files and that they hold no login, home folder or address | A merge commit (chosen: it keeps the two Windows commits as they were made) or a rebase of them | `git revert -m 1 3151038e` |
| D2 | The branch `s16-windows` is kept on GitHub until the maintainer's reply | Keep it (chosen: deleting a branch is the maintainer's call, though its commits are now in `v2`) or delete it | — |

## Final report

S16 is done: the install from `docs/v2/start.md` ran on a World Bank Windows machine (Windows Server 2022, build 20348, Python 3.15.2) and every step exited 0. C85 passes. Step 1 first failed because cmd kept the outer quotes of the command line; `cg.py` now starts a command on Windows through `cmd /s /c` (D66). C25 passes once #263 is closed.

The one question: do you accept S16, so that #263 is closed, its ClickUp task is set to done, and the branch `s16-windows` is deleted on GitHub (its commits are in `v2`)? Reply `accept #263`, or say what to leave open.

### The reply of 2026-12-09

The maintainer's reply, word for word: "accept #263". With it: #263 closed with a comment that quotes the reply, its ClickUp task set to `done`, and the branch `s16-windows` deleted on GitHub after a check that all its commits are in `v2`. C25 passes (record `0506` of the release work report; its first run, `0505`, exited 1 because GitHub's search did not yet list the issue as closed). C85 passes again (record `0017`). Undo: reopen the issue; recreate the branch from `28cb70de`.

