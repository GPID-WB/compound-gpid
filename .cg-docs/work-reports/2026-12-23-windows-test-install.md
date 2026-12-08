---
type: work-report
schema: 2
title: "Windows test install (S16, #263)"
date: 2026-12-23
status: in-progress
size: quick
plan: 
---

# Windows test install (S16, #263)

## Asked

The maintainer, on 2026-12-08: "should we commit and push before I initiatie the work on 263 in the Windows computer? what branch shoudl I work on there?"

Restated: slice S16 of the 2.0 release plan (`.cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md`, R60, C85, C25). The maintainer installs Compound GPID on a World Bank Windows machine from `docs/v2/start.md` alone, running each step of `.cg-docs/windows-install-checklist.md` through `cg.py evidence` with this file as `--report`, then commits the records and pushes them to a branch of their own, `s16-windows`, which the coordinator merges into `v2` on the Mac (decision D61 of the release work report). This report is made on the Mac beforehand, with its tier record, as step 2 of the checklist's "Before you start" asks. It is separate work, not tied to the plan by `plan:`, since `cg.py new` refuses a second unfinished work report on that plan (decision D57 of the release work report); its result goes back to the release work report, which holds S16.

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
| <a file the change created, changed or deleted> | <what changed in it, and why> |

## Checks

| Check | What a failure of it would show, and what it does not look at |
|---|---|
| <its ID in the plan, or its command> | <what it catches, and what it would miss> |

## Evidence

Code records each run of a check: its command, its exit code, its verdict, a digest of what it printed and the commit. `cg.py evidence` with this file as `--report` lists the records. They hold digests and counts and never data, and this file holds no data either.

- Digest of each output file the change produced or moved: <the path and its digest from `git hash-object`, before and after where there was a baseline; or "no output moved">
- Validation, for a number: <what it was compared with, and the two values; or "no number changed">

## Self-review

| Principle | Verdict | Finding, with file and line |
|---|---|---|
| P3 Deterministic by default | <PASS, FLAG or NOT APPLICABLE> | <the finding with file and line, or "none"> |
| P4 Prove it works | <PASS, FLAG or NOT APPLICABLE> | <the finding with file and line, or "none"> |
| P6 Smallest change | <PASS, FLAG or NOT APPLICABLE> | <the finding with file and line, or "none"> |

review-mode: self-review

## Not checked

<what you did not check, and why>

## Noticed but not touching

<unrelated things you saw and left alone, or "nothing">

## Decisions

Each choice the work made alone, and each action it took outside its files, with how to undo it. D1, D2 and so on number the decisions; A1, A2 and so on number the actions that cannot be undone, in the order of the `tier` records that stop for them, and each A row names its record. A row cites by its ID (F1, O1) or its pointer each finding of the review that `route` decided, each P0 or P1 finding still unfixed and each finding of the `ownership` verdict. A row that cites a finding decided `amend` or `dispute` has ★★ at the start of its "Decision or action" cell, and an `amend`'s says that it is a proposed amendment. Change no row after the human's reply: it holds for the list as it then read.

| ID | Decision or action | The options, and the choice with its reason | How to undo it |
|---|---|---|---|
| <D1, or A1 for an action that cannot be undone> | <what was decided or done; for an action, its tier record> | <the options and the choice, and why; for an action, "waits for a yes"> | <the command or step that undoes it, or "cannot be undone"> |

## Final report

<written last, for the human: what was done against each slice, the slices blocked and why, and the one question, which one reply answers as grilling.md lists>
