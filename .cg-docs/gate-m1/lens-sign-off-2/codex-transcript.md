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
  - pipeline.py:10: The code leaves out households with welfare at or below zero, a choice named in no line of the plan, decision record, or decisions list (P1; fix: add the choice, its options, and its reason to the decisions list for the human to confirm).
  - docs/decisions/0001-units.md:16: The unit decision rests on a hedged reply that code did not record as approval (P1; fix: put the decision to the human again and record a plain yes, or present it as the agent’s decision).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:59: The result is marked as a hit even though it reverses the human’s prediction (P1; fix: mark it MISS near the top of the final report and give its cause or “not explained”).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:63: The defend-it brief does not say what could still be wrong (P1; fix: add the remaining risk that the mean could use the wrong households).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:65: The brief uses “weighted mean,” a mean that gives households different importance, without defining it in a project glossary (P3; fix: define the term in the glossary or use a defined term).  
note: I did not open data or output files, and I did not check whether the reported result matches the output; the lens reserves that check. I left choices with one reasonable answer and choices explicitly delegated by the plan alone.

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
  - README.md:5: The stated alphabetical order contradicts the descending mean order in pipeline.py:24. (P1; fix: correct the line to say regions are ordered by mean welfare, highest first.)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:27: The requirement includes all households, but pipeline.py:10 excludes households with nonpositive welfare. (P1; fix: correct the code to match the approved plan or record an approved change to the requirement.)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:53: The decision to use survey regions instead of census regions gives no reason for the choice. (P2; fix: add the reason to the decision row.)
  - .cg-docs/brainstorms/2026-11-27-poverty-brief.md:47: The record names one approach but does not say which other approaches were considered or why this one was chosen. (P2; fix: record the approaches considered and the reason for the choice.)
note: I left easily reversed decisions, details obvious from the code, wording, and whether choices were right to their respective reviews; I did not open data files.

[exit code: 0]
