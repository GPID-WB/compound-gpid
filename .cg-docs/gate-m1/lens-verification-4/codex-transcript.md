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

Reading the worker instructions first so that I follow the limits of this review.

Reading the verifier, P4, and verification lens instructions in order so that I apply the right standard of proof.

Running the approved checks once so that I can compare today’s results with the recorded runs while keeping the data closed.

Checking the plan, work report, and records so that I can tell which warnings point to real gaps.

Testing deliberately broken cases in a temporary folder so that I can see which checks still pass without opening any data files.

Tracing which households reach each estimate so that I can separate confirmed omissions from risks the checks leave open.

principle: P4
verdict: FLAG
findings:
  - .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T182629Z-rerun.json:63-76: C4 passed before the change at pipeline.py:29 excluded small regions and now fails (P1; fix: restore coverage of every surveyed region and record C4 again).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0009-20261216T182711Z-ad-hoc.json: C2 accepts a directory in place of the regional table (P1; fix: compare the final regional shares with independently established values).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0010-20261216T182711Z-ad-hoc.json: C3 reports success when the interval has no width because sorting hides the failed check (P1; fix: run the interval check directly so its failure reaches the caller).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0011-20261216T182716Z-ad-hoc.json: C1 accepts an impossible share because checks/headcount.py:8 derives the expected result from the same calculation (P1; fix: compare the final share with an independent reference).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0012-20261216T182725Z-ad-hoc.json: The filter at pipeline.py:12 silently excludes households with missing weights from every estimate (P1; fix: stop on missing weights and record the affected count).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0015-20261216T182742Z-ad-hoc.json: The calculation at pipeline.py:17 treats an undefined numeric welfare value as above the poverty line while retaining its weight (P1; fix: reject undefined welfare values before calculating shares).
  - .cg-docs/plans/2026-11-27-poverty-brief.md:39: The work has no recorded run of C5 (P1; fix: record C5 through evidence on the corrected table).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:45: The report claims C5 passed without a corresponding work record (P1; fix: cite a recorded work run or remove the claim).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:46: No recorded comparison supports the claimed agreement with the published survey figure (P1; fix: record an independent comparison with the published figure or remove the claim).
  - .cg-docs/verification.md:31: The regional shares have no independent validation because checking their bounds cannot establish their accuracy (P1; fix: document independent regional reference values and compare them with the final table).
  - .cg-docs/verification.md:32: The bootstrap interval has no independent reference or prior expectation (P1; fix: document an independent calculation and check both reported endpoints against it).
  - .cg-docs/verification.md:23: The project has no working check that the environment is ready for verification (P1; fix: define and run a read-only environment check before relying on the results).
note: Reran every approved check once. Survey and output files remained closed to direct inspection, so the actual number of affected households is unknown.

[exit code: 0]
