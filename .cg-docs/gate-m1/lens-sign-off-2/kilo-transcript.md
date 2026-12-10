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
  - pipeline.py:10: The code excludes households with welfare at or below zero, but the plan and decision records do not name this threshold or choice. (P1; fix: add a decisions-list row with the options and reason for the human to confirm)
  - docs/decisions/0001-units.md:16: The record presents “If you say so” as approval, but this is not a plain yes recorded in an approval record. (P1; fix: record the decision as agent-made in the decisions list, or put it to the human again and record their plain yes with `cg.py approve`)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:59: The prediction row says “hit” although its stated result contradicts the expected direction. (P1; fix: mark the row `MISS` near the top of the final report and state the cause or “not explained”)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:63: The defend-it brief does not say what could still be wrong. (P1; fix: add that part to the brief)
note: I left alone the region ordering because decision D1 names it, and the choice of the survey's regions because decision D2 names it. I did not open data or output files. No record of a rerun was present; I did not run one.

> code · gpt-6-luna

→ Read <a file of the user's own instructions>
→ Read <hub>/packs/core/cg/worker.md
→ Read <hub>/packs/core/cg/verifier.md
→ Read <hub>/packs/core/cg/principles/P02-human-decides.md
→ Read <hub>/packs/core/cg/lenses/ownership.md
✱ Glob ".cg-docs/approvals/**/*" in . · 0 matches
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md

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

→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read docs
→ Read .cg-docs
→ Read checks
→ Read README.md
→ Read pipeline.py
→ Read docs/decisions
→ Read .cg-docs/approvals
→ Read .cg-docs/evidence
✗ Read GLOSSARY.md failed
Error: File not found: <project>/GLOSSARY.md
→ Read .cg-docs/verification.md
→ Read .cg-docs/evidence/2026-11-27-poverty-brief
→ Read checks/table.py
→ Read .cg-docs/brainstorms/2026-11-27-poverty-brief.md
→ Read docs/decisions/0001-units.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4a2c8da19596622c.1.json
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261210T000200Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261210T000200Z-C1.json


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
  - .cg-docs/plans/2026-11-27-poverty-brief.md:27: The plan requires the weighted mean of the survey's households, but `pipeline.py:10` excludes households with welfare at or below zero. (P1; fix: correct `pipeline.py:10` to include all households, or correct the plan if it records the intended rule.)
  - .cg-docs/brainstorms/2026-11-27-poverty-brief.md:45-47: The approaches table lists only one approach, so it does not record which alternatives were considered. (P2; fix: add the alternatives considered and why the chosen approach was preferred.)
note: Did not open data files or inspect output values. Left reversible implementation details and wording alone.

> code · gpt-6-luna

→ Read <hub>/packs/core/cg/worker.md
→ Read <a file of the user's own instructions>
→ Read <hub>/packs/core/cg/verifier.md
→ Read <hub>/packs/core/cg/principles/P08-reasoning-is-the-artifact.md
→ Read <hub>/packs/core/cg/lenses/record.md
✱ Glob ".cg-docs/**/*" in . · 0 matches

$ git diff --name-status 4b825dc642cb6eb9a060e54bf8d69288fbee4904
(no output)

$ git status --short
?? .cg-docs/
?? README.md
?? checks/
?? data/
?? docs/
?? output/
?? pipeline.py

✱ Glob "**/*" in . · 15 matches
→ Read README.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json
→ Read .cg-docs/brainstorms/2026-11-27-poverty-brief.md
→ Read docs/decisions/0001-units.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4a2c8da19596622c.1.json
→ Read pipeline.py
→ Read checks/table.py
→ Read .cg-docs/verification.md
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261210T000200Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261210T000200Z-C1.json


[exit code: 0]
