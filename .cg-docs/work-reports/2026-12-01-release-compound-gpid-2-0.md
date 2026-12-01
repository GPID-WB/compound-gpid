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

Q15 (in the same amendment): which `v2.0 order` the payload sends. Asked on 2026-12-01; waiting for the human's answer. Nothing has been sent to or fetched from ClickUp.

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

## Not checked

<what you did not check, and why>

## Noticed but not touching

<unrelated things you saw and left alone, or "nothing">
