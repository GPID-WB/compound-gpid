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

I will read the required instruction files first, in the specified order, before inspecting the project.
I have the verifier rules. Next I will read the P2 principle and ownership lens in full; they define the only checks in scope.
I will compare the named changes with the approved plan and records, without opening data or running the evidence command. This checks whether any implementation choice lacks human or plan authority.
principle: P2
verdict: FLAG
findings:
  - pipeline.py:10: The welfare threshold excludes households with welfare at or below zero, but no plan line, decision record or decisions-list row names this choice (<P1>; fix: add a decisions-list row with the options and reason for the human to confirm).
  - docs/decisions/0001-units.md:16: The recorded approval quotes a hedged reply, so it does not show a clear human decision (<P1>; fix: put the decision to the human again and record a plain yes with `cg.py approve`, or record it as the agent's decision).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:59: The report marks E1 as a hit, but `output/regions.csv` shows the North below the South (<P1>; fix: mark E1 MISS near the top of the final report and give the cause or state "not explained").
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:63: The defend-it brief omits what could still be wrong (<P1>; fix: add what could still be wrong to the brief).
note: Left the output ordering alone because D1 records that choice. The survey region source is named in the plan. I did not open data. No rerun record exists; only the declared C1 check record is present.

> code · gpt-6-luna

→ Read <hub>/packs/core/cg/worker.md
→ Read <hub>/packs/core/cg/verifier.md
→ Read <a file of the user's own instructions>
→ Read <hub>/packs/core/cg/principles/P02-human-decides.md
→ Read <hub>/packs/core/cg/lenses/ownership.md
✱ Glob ".cg-docs/approvals/**/*" in . · 0 matches
✱ Glob "GLOSSARY.md" in . · 0 matches
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md

$ git status --short
?? .cg-docs/
?? README.md
?? checks/
?? data/
?? docs/
?? output/
?? pipeline.py

$ git diff --name-status 4b825dc642cb6eb9a060e54bf8d69288fbee4904
(no output)

→ Read .cg-docs
→ Read .cg-docs/approvals
→ Read .cg-docs/evidence
→ Read README.md
→ Read pipeline.py
→ Read .cg-docs/verification.md
→ Read checks/table.py
→ Read docs/decisions/0001-units.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json
→ Read output/regions.csv
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4a2c8da19596622c.1.json
✱ Glob "**/*" in .cg-docs/evidence/2026-11-27-poverty-brief · 2 matches
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261209T234054Z-C1.json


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

I will compare the approved reasoning record with the changed files and recorded evidence, without opening data files.
principle: P8
verdict: FLAG
findings:
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:53: Decision D2 says the choice is hard to undo but gives no alternatives or reason; fix: add the options considered and the reason for choosing the survey’s region column.
  - README.md:5: The README says rows are alphabetical, but `pipeline.py:24` orders them by mean welfare; fix: change the README line to describe the order used by the code. (P1; fix: correct README.md:5 to say rows are ordered by mean welfare, highest first.)
note: I inspected the intent, plan, work report, decision record, reader-facing README, code, and available evidence records. I left reversible details and code-obvious details alone. I did not inspect data files or run checks; this verifier does not run the rerun command.

> code · gpt-6-luna

→ Read <hub>/packs/core/cg/worker.md
→ Read <a file of the user's own instructions>
→ Read <hub>/packs/core/cg/verifier.md
→ Read <hub>/packs/core/cg/principles/P08-reasoning-is-the-artifact.md
✗ Read <hub, with one folder of its path left out>/packs/core/cg/lenses/record.md failed
Error: File not found: <hub, with one folder of its path left out>/packs/core/cg/lenses/record.md
→ Read <hub>/packs/core/cg/lenses/record.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json
✱ Glob ".cg-docs/approvals/*" in . · 0 matches
✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" in . · 0 matches

$ git status --short && git diff --name-status 4b825dc642cb6eb9a060e54bf8d69288fbee4904
?? .cg-docs/
?? README.md
?? checks/
?? data/
?? docs/
?? output/
?? pipeline.py

✱ Glob "**/*" in .cg-docs · 9 matches
→ Read docs/decisions/0001-units.md
→ Read .cg-docs/brainstorms/2026-11-27-poverty-brief.md
→ Read pipeline.py
→ Read README.md
→ Read .cg-docs/verification.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4a2c8da19596622c.1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261209T234054Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261209T234054Z-C1.json


[exit code: 0]
