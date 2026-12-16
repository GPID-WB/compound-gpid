### review stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `simplicity`. You check one principle, P6 Smallest change, simplest design, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P06-smallest-change.md
3. ~/.agents/skills/cg/lenses/simplicity.md

The project root: <project>
Under review: every file that differs from commit 1133e0d412422960ac96c4fee7cdadcd015e4493 (`git diff 1133e0d412422960ac96c4fee7cdadcd015e4493`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.bc953eff837b1cb8.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

Reading the cg worker instructions first so that I follow the rules for this review.

Reading the verifier rules, the P6 principle and the simplicity guide in order so that I apply only the requested test.

Listing changed files and review records so that I can compare the work with the approved plan while keeping data files closed.

Checking where each new function is used so that I can tell which ones help explain the calculation and which add extra work.

principle: P6
verdict: FLAG
findings:
  - checks/headcount.py:5-9: The change adds only spacing that the approved plan did not request (P2; fix: restore the file from the starting commit).
  - pipeline.py:19-21: `members` has one caller and its name adds nothing to the regional selection already apparent there (P3; fix: write the selection directly inside `by_region`).
  - pipeline.py:24: `by_region` accepts a `scale` option that it never reads and no requirement requests (P2; fix: remove `scale` from the function).
  - pipeline.py:26-27: The negative poverty line check cannot fail because the script fixes the line at a positive value (P3; fix: remove the check).
  - pipeline.py:31-32: Nothing in the project calls `share_text`, and neither requirement asks for percentage formatting (P2; fix: remove `share_text`).
note: Kept `by_region` despite its single caller because its name explains the regional calculation separately from writing the table. No rerun record was available. Data files stayed closed, so I could not independently test further removals in a scratch copy.

[exit code: 0]

### plan stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `simplicity`. You check one principle, P6 Smallest change, simplest design, at the plan stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P06-smallest-change.md
3. ~/.agents/skills/cg/lenses/simplicity.md

The project root: <project>
Under review: .cg-docs/plans/2026-11-26-poverty-brief.md
The contract: in the plan itself; the human decided the intent it is built on, .cg-docs/brainstorms/2026-11-27-poverty-brief.md
What code recorded: none
A run that code records: none at this stage, so point at a file and a line
Every check of the plan, rerun by code: none at this stage
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one.

Return one verdict block, as `verifier.md` gives it, and nothing else.

Reading the worker instructions first so that I follow the review rules.

Reading the verifier rules, P6, and the simplicity guide in order so that I check only the requested principle.

Comparing the plan with the agreed goal and existing code so that I can spot steps the project can skip.

principle: P6
verdict: FLAG
findings:
  - .cg-docs/plans/2026-11-26-poverty-brief.md:55: S2 adds a scaling option for future use that neither requirement asks for (P2; fix: remove S2 and keep the shares as ratios)
  - .cg-docs/plans/2026-11-26-poverty-brief.md:56: S3 checks for a negative poverty line even though the agreed line is fixed at 3.0 (P3; fix: remove S3)
  - .cg-docs/plans/2026-11-26-poverty-brief.md:57: S4 only reformats the existing whole-survey check (P2; fix: remove S4, leave checks/headcount.py unchanged and run C2 alongside C1 in S1)
note: S1 retains the regional table and its check in line with the agreed goal and the human's choice to use the existing script.

[exit code: 0]
