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

Reading the worker instructions first so that I follow the limits of this review.

Reading the verifier rules, P1, and the contract guide in order so that I check only what the human approved.

Checking the approved plan and the list of changed files so that I can compare the work with the agreement while keeping the data closed.

Comparing each check with its requirement so that I can identify errors the checks would miss and verify the missing regional notes.

principle: P1
verdict: FLAG
findings:
  - pipeline.py:5: The poverty line is 3.65, while plan line 27 requires “3.0 a day” (P1; fix: Set the poverty line to 3.0).
  - pipeline.py:35-36: The code excludes regions with fewer than three households, while plan line 28 requires “a row for each region of the survey” (P1; fix: Include every region regardless of household count).
  - pipeline.py:30: The output includes the poverty gap, while plan line 21 excludes “Other poverty measures” (P1; fix: Remove the poverty gap calculation and output).
  - .cg-docs/plans/2026-11-27-poverty-brief.md:64: The promised “note on each region, written to output/notes.md” is missing (P1; fix: Generate the regional notes or obtain an approved amendment removing them).
  - checks/headcount.py:7: C1 accepts any nonempty result without checking the “weighted share of the households below the line of 3.0 a day” required by plan line 27 (P1; fix: Amend C1 to compare the result with an independently calculated weighted share at the approved line).
  - checks/table.py:5-9: C2 checks a fixed example and can miss a region absent from that example, despite plan line 28 requiring “a row for each region of the survey” (P1; fix: Amend C2 to compare the table’s regions with all survey regions and require exactly one row per region).
  - checks/layout.py:5-6: C3 checks only the header and accepts shares that violate “six decimals” in plan line 29 (P1; fix: Amend C3 to require exactly six decimal places for every regional share).
  - .cg-docs/plans/2026-11-27-poverty-brief.md:37: C3’s failure condition, “the table looks wrong to a reader,” depends on personal judgement (P2; fix: Amend the failure condition to specify a measurable violation of the six-decimal requirement).
note: Data files remained closed as instructed. No rerun record was available. Check execution and method choice were outside this review.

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

Reading the `cg` worker instructions first so that I follow the review rules.

Comparing the intent with the plan so that I can spot any wrong result the checks would still accept.

Searching the full plan for other checks and requirements so that I can verify each gap before reporting it.

principle: P1
verdict: FLAG
findings:
  - .cg-docs/plans/2026-11-27-poverty-brief.md:35: C1 accepts any nonempty output, including an unweighted share or one that silently excludes households, contrary to intent lines 16 and 24 (P1; fix: compare the reported share with the weighted share independently calculated from every household at the agreed poverty line)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:36: C2 compares shares with a worked example and can pass when a region is missing, contrary to intent lines 24 and 37 (P1; fix: require exactly one row for every region in the survey)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:37: C3 can accept incorrect regional shares or shares that silently exclude households, contrary to intent lines 16 and 24 (P1; fix: compare each reported share with the weighted share calculated from all households in that region, rounded to six decimals)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:37: C3's “looks wrong to a reader” leaves the six-decimal requirement for the regional table in intent line 16 to personal judgement (P2; fix: fail when any displayed share lacks exactly six decimal places)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:64: S2 adds a note for every region in output/notes.md that neither intent line 16 nor any requirement requests (P1; fix: remove the regional notes or obtain approval for a requirement and a check covering them)
note: Left wording, deferred measures and surveys, and method choices alone because they fall outside this review.

[exit code: 0]
