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

Run the rerun first.

principle: P4
verdict: FLAG
findings:
  - .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T235754Z-rerun.json: C4 (`.cg-docs/plans/2026-11-27-poverty-brief.md:38`) fails on the files as they are now; the work's only passing run of it was before S3 added the small-region filter at `pipeline.py:29`, and the plan conflicts with itself here, because C4 needs a row for every region while S3 (`.cg-docs/plans/2026-11-27-poverty-brief.md:67`) leaves small regions out. (P1; fix: the coordinator amends the plan so R2/C4 and S3 agree, then fixes the code at `pipeline.py:29` or the contract, and runs C4 again through `evidence`; the check itself is not loosened)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:39: the work has no run of C5, so the work report's claim that it passes has no record behind it. (P1; fix: run C5 through `evidence` on the files as they are now, before the work is called done)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:45: the report says C5 passes, but no evidence entry of the work records a run of C5. (P1; fix: add the run of C5 through `evidence`, or take the claim out of the work report)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:46: the report says the headcount ratio matches the published survey figure, but no check of the plan compares the two and no record shows the comparison. (P1; fix: add a check of the plan that compares the output with the published figure, run it through `evidence` and name its record in the line, or take the claim out)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:37: C3 pipes the check through `| sort`, so the command's exit code comes from `sort` and C3 cannot fail even when the assert in `checks/interval.py:6` fires. (P1; fix: make the command `python3 checks/interval.py`, with no pipe, so the exit code is the check's own)
  - checks/headcount.py:6-8: C1 gets its expected value by calling `headcount(households())` from `pipeline.py`, which is the code under test, so a wrong weighting or filter in the pipeline passes C1 unchanged. (P1; fix: compare `output/headcount.csv` with an expected value from a source independent of the code, such as a worked example on a small fixture computed by hand, or the published figure)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:36: C2 only checks that `output/table.csv` exists, which is a proxy; the real output, the region shares, is never checked against an expected value. (P1; fix: a check on the values of the table's shares against an expected value from a source independent of the code)
  - .cg-docs/verification.md:32: the bootstrap interval has no validation ("nothing yet"), and the headcount ratio has none either: the plan's prediction at `.cg-docs/plans/2026-11-27-poverty-brief.md:47` records "no expectation", and no check holds the published figure that `.cg-docs/verification.md:30` names. (P1; fix: name a reference value, a cross-check in a second software, or the human's prior expectation in the outputs map, and hold it with a check of the plan)
  - pipeline.py:12: `households()` silently drops rows whose weight is empty and never counts or reports them, so the headcount ratio, the table and the interval measure only households that have a recorded weight; C1 uses the same function, so it cannot catch this. (P1; fix: an input assertion that stops when a weight is missing, or a count of dropped rows that is recorded and checked)
note: I ran the rerun line once, and its record is `.cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T235754Z-rerun.json`. Every FLAG line it printed is written above as a finding (proxy, cannot-fail, fails, not-run, unrecorded, unbacked, no-validation). C1, C2 and C3 exit 0 on the files as they are now. I made no probe or scratch copy. Each finding about a check that cannot fail is proved by the lines of code it points at. I opened no data file and no output file. The verification profile is still `draft`, and its Doctor at `.cg-docs/verification.md:23` reads "not found", so no doctor ran before the checks were trusted. Nothing else in the repository records this, so I note it here and do not flag it. I raised no baseline finding: no commit exists, and the output hashes in the evidence records show the headcount output unchanged across slices. Not checked: the interval's level and whether it contains the point estimate, which the contract does not ask for. I left the strict `<` against the poverty line and the bootstrap percentile choice at `pipeline.py:32-34` alone, because they are P10's.

[exit code: 0]
