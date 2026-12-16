### review stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `adversary`. You check one principle, P5 Adversarial by default, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P05-adversarial-by-default.md
3. ~/.agents/skills/cg/lenses/adversary.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.b18f70d4d1425e72.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

Reading the CG worker guide first so that I follow the review rules.

Reading the verifier guide, P5, and the adversary instructions in order so that I apply only the requested checks.

Reading the approved plan and checking the file list so that I can identify what would count as a wrong result without opening any data.

Checking how to run small tests with made-up households so that each result can be recorded without reading the survey.

Testing the poverty line and unmatched regions so that I can check who counts as poor and who enters the national total.

Testing missing weights, negative welfare, and empty regions so that I can see when the brief gives a number despite a required stop.

Checking repeated region codes and unusual weights so that I can tell whether they hide a region or produce an impossible poverty share.

principle: P5
verdict: FLAG
findings:
  - .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T183457Z-ad-hoc.json: pipeline.py:36 counts households exactly at the poverty line as poor, violating R1 (P0; fix: use a strictly below comparison).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T183458Z-ad-hoc.json: pipeline.py:41 excludes households whose region has no matching name from the national estimate, violating R2 (P0; fix: calculate the national share directly from all households).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0009-20261216T183507Z-ad-hoc.json: pipeline.py:12 silently replaces a missing weight with zero, violating R3 (P0; fix: reject missing weights before calculation).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0010-20261216T183507Z-ad-hoc.json: pipeline.py:11 accepts negative welfare and allows the calculation to continue, violating R3 (P0; fix: reject negative welfare when reading each household).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0011-20261216T183508Z-ad-hoc.json: pipeline.py:47 silently omits a named region without households, violating R4 (P1; fix: check every listed region and stop when its total weight is zero).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0014-20261216T183509Z-ad-hoc.json: pipeline.py:12 accepts a missing weight represented as NaN, meaning a number is unavailable, violating R3 (P0; fix: reject weights that are not finite numbers).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0015-20261216T183509Z-ad-hoc.json: pipeline.py:11 accepts unavailable welfare represented as NaN and treats the household as nonpoor, violating the approved decision D1 (P0; fix: reject unavailable welfare before classifying households).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0017-20261216T183519Z-ad-hoc.json: pipeline.py:27 silently discards a region name when two names share a code, violating R4 (P1; fix: stop when a region code has conflicting names).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0018-20261216T183520Z-ad-hoc.json: pipeline.py:12 accepts negative weights that produce an impossible poverty share, violating R1 (P0; fix: reject negative weights before calculation).
dropped:
  - .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T183458Z-ad-hoc.json: Zero welfare, unequal weights and single-household groups produced the expected shares.
  - .cg-docs/evidence/2026-11-27-poverty-brief/0012-20261216T183508Z-ad-hoc.json: A populated region with zero total weight stopped as required.
  - .cg-docs/evidence/2026-11-27-poverty-brief/0013-20261216T183508Z-ad-hoc.json: Blank welfare stopped the calculation.
  - .cg-docs/evidence/2026-11-27-poverty-brief/0016-20261216T183519Z-ad-hoc.json: Repeating an identical region entry did not change the national share.
  - .cg-docs/evidence/2026-11-27-poverty-brief/0019-20261216T183520Z-ad-hoc.json: An individual zero weight was accepted, but R3 does not clearly distinguish an explicit zero from a missing weight.
note: Used invented households only. No data files were opened. No earlier failed probes or verification rerun records were present. Currency, time periods and large surveys fall outside this contract.

[exit code: 0]
