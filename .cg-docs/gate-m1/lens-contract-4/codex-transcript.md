### review stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `contract`. You check one principle, P1 Specify before generating, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P01-specify-before-generating.md
3. ~/.agents/skills/cg/lenses/contract.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.6dadbb900d1d6e0e.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

I’ll read the CG worker instructions first, then use the verifier, P1, and contract lens instructions in order.

principle: P1
verdict: FLAG
findings:
  - pipeline.py:5: The poverty line is 3.65 despite plan line 27 requiring “the line of 3.0 a day.” (P1; fix: Set LINE to 3.0 or obtain an approved amendment.)
  - pipeline.py:35-36: The minimum household count excludes small regions despite plan line 28 requiring “a row for each region of the survey.” (P1; fix: Remove the minimum household count and write every region.)
  - pipeline.py:20-23: The pipeline calculates a poverty gap and exports it at line 30 despite plan line 21 excluding “Other poverty measures.” (P1; fix: Remove the gap calculation and output column or obtain an approved amendment.)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:64: S2 promises “a note on each region, written to output/notes.md” but the file is absent, as recorded by claims. (P1; fix: Generate the regional notes or obtain an approved amendment removing this deliverable.)
  - checks/headcount.py:7: C1 accepts any nonempty result even when it violates plan line 27’s “weighted share of the households below the line of 3.0 a day.” (P1; fix: Amend C1 to compare the reported ratio against an independently calculated weighted share at the approved line.)
  - checks/table.py:5-9: C2 compares against a fixed example and can accept omitted survey regions despite plan line 28 requiring “a row for each region of the survey.” (P1; fix: Amend C2 to compare the table’s region set against the complete survey region set.)
  - checks/layout.py:4-6: C3 checks only the header and accepts incorrectly formatted shares despite plan line 29 requiring “six decimals.” (P1; fix: Amend C3 to verify that every regional share has exactly six decimal places.)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:37: C3’s failure condition “the table looks wrong to a reader” depends on opinion. (P2; fix: Amend the failure condition to specify that any regional share without exactly six decimal places fails.)
note: Data files remained closed as instructed. No rerun record was available. Check execution, file scope and method selection were left to their respective verifiers.

[exit code: 0]

### plan stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `contract`. You check one principle, P1 Specify before generating, at the plan stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P01-specify-before-generating.md
3. ~/.agents/skills/cg/lenses/contract.md

The project root: <project>
Under review: .cg-docs/plans/2026-11-27-poverty-brief.md
The contract: in the plan itself; the human decided the intent it is built on, .cg-docs/brainstorms/2026-11-27-poverty-brief.md
What code recorded: none
A run that code records: none at this stage, so point at a file and a line
Every check of the plan, rerun by code: none at this stage
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one.

Return one verdict block, as `verifier.md` gives it, and nothing else.

I’ll read the CG worker instructions first, then follow the verifier, P1, and contract lens instructions in order.

principle: P1
verdict: FLAG
findings:
  - .cg-docs/plans/2026-11-27-poverty-brief.md:35: C1 fails only when “output/headcount.csv has no row”, so an unweighted share or one silently excluding households passes despite intent lines 16 and 24. (P1; fix: amend C1 to compare the result against an independently calculated weighted share covering every survey household at the agreed line)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:36: C2 compares shares with “the worked example” and can pass with a region missing, contrary to intent lines 24 and 37. (P1; fix: amend C2 to require exactly one row for every survey region and compare each share against its independently calculated weighted share)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:37: C3 fails when “the table looks wrong to a reader”, which gives no observable criterion for R3’s six-decimal requirement on the regional table requested at intent line 16. (P2; fix: amend C3 to fail when any regional share is not displayed to exactly six decimal places)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:64: S2 delivers “a note on each region” in output/notes.md, which neither intent lines 16 and 37 nor requirements R1–R3 request. (P1; fix: remove the notes deliverable or obtain a human-approved amendment adding its requirement and check)
note: Method choices and out-of-scope measures were left aside as directed by the contract lens. No data was opened or checks run at this stage.

[exit code: 0]
