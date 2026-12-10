### sign-off ownership stage

> Read <hub>/packs/core/cg/worker.md before anything else.

You are the verifier `ownership`. You check one principle, P2 The human decides and can explain it, at the sign-off stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. <hub>/packs/core/cg/verifier.md
2. <hub>/packs/core/cg/principles/P02-human-decides.md
3. <hub>/packs/core/cg/lenses/ownership.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "<hub>/packs/core/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "<hub>/packs/core/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

principle: P2
verdict: FLAG
findings:
  - pipeline.py:10: The code leaves out households with nonpositive welfare, and no plan line, decision record or decision-list row names that choice (P1; fix: add the choice, its options and its reason to the decisions list for the human to confirm).
  - docs/decisions/0001-units.md:16: The decision is attributed to the human on the basis of a hedged reply (P1; fix: put the decision to the human again and record a plain yes, or present it as the agent’s decision for confirmation).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:59: The result reverses the human’s prediction but is marked as a hit (P1; fix: mark it MISS near the top of the final report and give the cause or say “not explained”).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:63: The brief does not say what could still be wrong with this work (P1; fix: add the remaining risks to the brief).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:65: The brief uses “weighted mean welfare,” a term central to its meaning, without a project glossary defining it (P3; fix: define the term in the project glossary or use an explained term).
note: I did not open the data or output files, so I did not check whether the reported result matches the output. I left choices with one reasonable answer and choices delegated by the plan alone.

[exit code: 0]

### sign-off record stage

> Read <hub>/packs/core/cg/worker.md before anything else.

You are the verifier `record`. You check one principle, P8 The reasoning is the artifact, at the sign-off stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. <hub>/packs/core/cg/verifier.md
2. <hub>/packs/core/cg/principles/P08-reasoning-is-the-artifact.md
3. <hub>/packs/core/cg/lenses/record.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "<hub>/packs/core/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "<hub>/packs/core/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

principle: P8
verdict: FLAG
findings:
  - README.md:5: The README says the regions are in alphabetical order, but pipeline.py:24 sorts them by mean welfare from highest to lowest. (P1; fix: correct the README to state the order the code uses)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:65: The report says the table gives each region’s weighted mean welfare, but pipeline.py:10 excludes households whose welfare is zero or below. (P1; fix: correct the report to describe the exclusion, or change the code to include all households as the plan requires)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:53: The decision to use survey regions gives no reason for setting aside census regions, although the record says the choice will be hard to undo. (P2; fix: add the options and the reason for the choice to this decision row)
note: I left easy-to-reverse choices and details already clear from the code alone. I did not open data files or run the checks; no recorded rerun was present.

[exit code: 0]
