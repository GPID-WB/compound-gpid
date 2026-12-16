### review stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `simplicity`. You check one principle, P6 Smallest change, simplest design, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P06-smallest-change.md
3. ~/.agents/skills/cg/lenses/simplicity.md

The project root: <project>
Under review: every file that differs from commit 054327b1eedb463052fe1845d4de715faa712f6f (`git diff 054327b1eedb463052fe1845d4de715faa712f6f`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.bc953eff837b1cb8.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

Reading the worker instructions first so that I follow the review rules.

Reading the verifier, P6, and simplicity instructions in order so that I check only whether the change is as small and simple as the plan allows.

Comparing the file list with the approved plan so that I can spot extra changes while keeping the data closed.

Checking where each new function is used so that I can tell which ones help explain the calculation and which ones add work.

principle: P6
verdict: FLAG
findings:
  - checks/headcount.py:5-9: Only spacing changed, which the approved plan does not request (P2; fix: restore the file to its original version)
  - pipeline.py:24: The regional calculation never uses `scale`, and the approved plan requires no scaling option (P2; fix: remove `scale` from the function)
  - pipeline.py:31-32: Nothing in the project calls `share_text` (P2; fix: remove the function)
  - pipeline.py:26-27: The negative poverty line check cannot fail because line 5 fixes the poverty line at a positive value (P3; fix: remove the check)
note: Kept `members` and `by_region` because their names make household selection and regional calculation easier to follow. No rerun record was available. I left the data closed and did not run the checks, which are reserved for the verification reviewer.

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

Reading the verifier, P6, and simplicity instructions in order so that I apply only the requested checks.

Comparing the plan with the agreed goal and existing code so that I can spot work the brief can do without.

principle: P6
verdict: FLAG
findings:
  - .cg-docs/plans/2026-11-26-poverty-brief.md:55: S2 adds an option to scale shares that neither requirement asks for. (P2; fix: remove S2 and the scaling option)
  - .cg-docs/plans/2026-11-26-poverty-brief.md:56: S3 checks whether the poverty line is negative even though the agreed poverty line is fixed and positive. (P3; fix: remove S3 and its check)
  - .cg-docs/plans/2026-11-26-poverty-brief.md:57: S4 changes only the layout of the existing whole-survey check. (P2; fix: remove S4 and keep checks/headcount.py as originally written)
note: S1 alone meets both requirements when the existing whole-survey check is retained. The human chose to keep the table in the same script. No checks were run at the plan stage.

[exit code: 0]
