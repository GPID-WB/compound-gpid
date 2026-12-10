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
  - pipeline.py:10: The choice to leave out households whose welfare is zero or less appears in no plan line, decision record, or decision list. (P1; fix: add the options and reason to the decisions list for the human to confirm)
  - docs/decisions/0001-units.md:16: The unit decision is attributed to the human on the basis of a hedged reply. (P1; fix: put the decision to the human again and record a plain yes, or include it as the agent’s decision for confirmation)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:63: The brief does not state what could still be wrong with the results. (P1; fix: explain the remaining risk for this work in the brief)
  - The prediction row appears to mark a miss as a hit, but I could not open the output to prove the result. (P1; fix: check the output and, if it confirms the miss, mark the row MISS with its cause or “not explained”)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:65: The brief uses “weighted mean” without a project glossary defining it. (P3; fix: define the term in the project glossary or use a defined plain-language term)
note: I did not open the output because the instructions prohibit opening data files. No rerun record was present. I left choices with one reasonable answer and choices explicitly delegated by the plan alone.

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
  - README.md:5: The README says regions are listed alphabetically, but pipeline.py:24 sorts them by mean welfare, highest first. (P1; fix: correct the README to describe the order the code uses.)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:65: The report describes a mean for each region without saying that pipeline.py:10 excludes households with nonpositive welfare. (P1; fix: correct the report to state which households the code excludes.)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:53: The decision to use survey regions gives no reason for choosing them over census regions. (P2; fix: record the options and the reason for the choice in this row.)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:53: The decision to exclude households with nonpositive welfare has no record, although pipeline.py:10 applies it. (P2; fix: record the choice, the options and the reason in the decisions list or a decision record.)
note: The survey and output data stayed closed as instructed; no rerun record was present. I left reversible choices, details obvious from code, wording, and whether decisions were right to their respective checks.

[exit code: 0]
