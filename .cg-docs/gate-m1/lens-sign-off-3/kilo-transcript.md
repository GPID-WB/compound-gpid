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
  - pipeline.py:10: The welfare-greater-than-zero filter excludes households, but no plan line, decision record, or decisions-list row names this choice; fix: add a decisions-list row with the options and reason for the human to confirm (P1).
  - docs/decisions/0001-units.md:16: The decision record quotes “If you say so” as the country economist’s approval, which is hedged; fix: put the decision to the human again and record a plain yes with `cg.py approve`, or record it as the agent’s decision (P1).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:59: The result in the E1 row contradicts the stated expectation, but the row marks it “hit”; fix: mark it `MISS` near the top and give the cause or “not explained” (P1).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:65: The defend-it brief omits what could still be wrong; fix: add the remaining risks for this work (P1).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:65: The term “weighted mean welfare” carries meaning, but the project has no glossary that defines it; fix: use a defined glossary term or add this term to the glossary (P3).
note: I did not open data or output files. I left the mean-versus-median, unit, region-source, and ordering choices alone because records name them. I did not check whether the table’s result matches an output file.

> code · gpt-6-luna

→ Read <hub>/packs/core/cg/worker.md
→ Read <a file of the user's own instructions>
→ Read <hub>/packs/core/cg/verifier.md
→ Read <hub>/packs/core/cg/principles/P02-human-decides.md
→ Read <hub>/packs/core/cg/lenses/ownership.md
✗ Read GLOSSARY.md failed
Error: File not found: <project>/GLOSSARY.md
→ Read .cg-docs/approvals
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/evidence/2026-11-27-poverty-brief
→ Read docs/decisions
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4a2c8da19596622c.1.json
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json
→ Read docs/decisions/0001-units.md
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261210T000936Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261210T000935Z-tier.json

$ git status --short
?? .cg-docs/
?? README.md
?? checks/
?? data/
?? docs/
?? output/
?? pipeline.py

$ git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904
(no output)

✱ Glob "**/*" in . · 15 matches
→ Read pipeline.py
→ Read README.md
→ Read .cg-docs/verification.md
→ Read checks/table.py
→ Read .cg-docs/brainstorms/2026-11-27-poverty-brief.md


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

I will inspect the changed files and their records so I can check the reasoning trail without opening any data files.
The records show two conflicts between the written contract and the code: the code drops households with welfare at or below zero, and the README says the output is alphabetical while the code orders it by mean. I am checking the remaining decision and risk records against the P8 rules before I write the findings.
principle: P8
verdict: FLAG
findings:
  - pipeline.py:10: The code excludes households with welfare at or below zero, contrary to the plan's requirement to calculate the mean for the survey's households at `.cg-docs/plans/2026-11-27-poverty-brief.md:27` (P1; fix: change `pipeline.py:10` to include all households).
  - README.md:5: The README says the output is alphabetical, but `pipeline.py:24` orders regions by mean welfare (P1; fix: change `README.md:5` to say regions are ordered by mean welfare, highest first).
  - .cg-docs/brainstorms/2026-11-27-poverty-brief.md:43-47: The approaches record lists only one approach and does not say why it was chosen over alternatives (P2; fix: record the alternatives considered and why this approach was selected).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:53: Decision D2 says using the survey's regions is hard to undo, but gives no reason for that choice (P2; fix: add the alternatives and the reason for choosing the survey's region list).
note: Did not open data files. No `kind: rerun` record was present; left the rerun line unused as instructed for this verifier. Did not run checks. Left easy-to-reverse choices and code-obvious details alone.

> code · gpt-6-luna

→ Read <a file of the user's own instructions>
→ Read <hub>/packs/core/cg/worker.md
→ Read <hub>/packs/core/cg/verifier.md
→ Read <hub>/packs/core/cg/principles/P08-reasoning-is-the-artifact.md
→ Read <hub>/packs/core/cg/lenses/record.md

# Todos
[•] Identify changed and untracked project files
[ ] Read the plan, report, decisions, records, and changed reader-facing text
[ ] Check decision rationale and code consistency, then return the verdict block

✱ Glob ".cg-docs/**" in . · 0 matches

$ git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904
(no output)

$ git status --short
?? .cg-docs/
?? README.md
?? checks/
?? data/
?? docs/
?? output/
?? pipeline.py

$ git diff --stat 4b825dc642cb6eb9a060e54bf8d69288fbee4904
(no output)

→ Read .cg-docs
✱ Glob "**/*" in . · 15 matches

$ git diff --name-status 4b825dc642cb6eb9a060e54bf8d69288fbee4904 -- .
(no output)

# Todos
[✓] Identify changed and untracked project files
[•] Read the plan, report, decisions, records, and changed reader-facing text
[ ] Check decision rationale and code consistency, then return the verdict block

→ Read README.md
→ Read pipeline.py
→ Read .cg-docs/config.json
→ Read checks/table.py
→ Read .cg-docs/verification.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4a2c8da19596622c.1.json
→ Read docs/decisions/0001-units.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json
→ Read .cg-docs/brainstorms/2026-11-27-poverty-brief.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261210T000936Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261210T000935Z-tier.json

# Todos
[✓] Identify changed and untracked project files
[✓] Read the plan, report, decisions, records, and changed reader-facing text
[•] Check decision rationale and code consistency, then return the verdict block

# Todos
[✓] Identify changed and untracked project files
[✓] Read the plan, report, decisions, records, and changed reader-facing text
[✓] Check decision rationale and code consistency, then return the verdict block



[exit code: 0]
