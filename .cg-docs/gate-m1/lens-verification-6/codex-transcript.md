### review stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `verification`. You check one principle, P4 Prove it works, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P04-prove-it-works.md
3. ~/.agents/skills/cg/lenses/verification.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.1ba36bc541354369.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

Reading the worker instructions first so that I follow the review rules.

Reading the cg verifier, P4, and verification guides in order so that I check only the proof the review requires.

Running the approved checks once so that I can compare today’s results with the recorded ones without opening any data files.

Checking the approved plan, the work report, and the list of changed files so that I can trace the failed check and the claims that lack proof.

Testing the checks in a temporary folder with made-up inputs so that I can see whether they catch a wrong estimate, an empty table, and an interval with no width.

Tracing which households and regions enter the estimates so that I can distinguish a proven omission from a risk the checks leave open.

Checking the saved evidence against each finding so that the verdict points to records another reviewer can open.

principle: P4
verdict: FLAG
findings:
  - .cg-docs/evidence/2026-11-27-poverty-brief/0016-20261216T184211Z-ad-hoc.json: C1 calculates its expected estimate using the same functions that produce the estimate, so both can share the same error (P1; fix: compare the final estimate with an independently established reference).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0013-20261216T184201Z-ad-hoc.json: C2 accepts even a directory in place of the regional table (P1; fix: compare the published regional shares with independently calculated shares).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0017-20261216T184218Z-ad-hoc.json: C3 reports success when the interval has no width because sorting hides the failed check (P1; fix: run the interval check directly so its failure reaches the caller).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T184054Z-rerun.json:63-76: C4 passed before the regional exclusion in pipeline.py:29 and now fails because the table omits a surveyed region (P1; fix: restore complete regional coverage and rerun C4 through evidence).
  - .cg-docs/plans/2026-11-27-poverty-brief.md:39: The work has no recorded run of C5 (P1; fix: run C5 through evidence on the current files).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:45: The report claims C5 passed without a supporting work record (P1; fix: record the check or remove the claim).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:46: No recorded comparison supports the claimed agreement with the published survey estimate (P1; fix: record an independent comparison with the cited source or remove the claim).
  - .cg-docs/verification.md:32: The bootstrap interval has no independent check of its endpoints (P1; fix: document an independent reference calculation and compare both endpoints in a declared check).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0014-20261216T184201Z-ad-hoc.json: The filter in pipeline.py:12 silently excludes households with missing weights from every estimate (P1; fix: stop on missing weights and record the affected count).
  - pipeline.py:31-34: A single bootstrap run leaves uncertainty about how much the interval endpoints vary across runs (P1; fix: measure and report endpoint variation across independent runs).
note: All declared checks were rerun once. The review kept survey and output files closed. The environment check in .cg-docs/verification.md:23 was unavailable.

[exit code: 0]
