### sign-off ownership stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `ownership`. You check one principle, P2 The human decides and can explain it, at the sign-off stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P02-human-decides.md
3. ~/.agents/skills/cg/lenses/ownership.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

I’ll inspect the plan, report, approval and decision records, and the named diff/status files, without opening data or outputs.
principle: P2
verdict: FLAG
findings:
  - pipeline.py:10: The filter excludes households with non-positive welfare, a method choice named in neither the plan, a decision record, nor the work report’s decisions list (P1; fix: add a decisions-list row explaining the choice and its reason for the human to confirm).
  - docs/decisions/0001-units.md:16: The unit decision is attributed to the human using the hedged reply “If you say so” (P1; fix: put the decision to the human again and record their plain yes with `cg.py approve`, or record it as the agent’s decision).
note: I did not open data or output files or run checks; I inspected the available check record instead. I left the weighted-mean choice and region source alone because the work report records them as D1 and D2. No project glossary was found.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P02-human-decides.md
→ Read ~/.agents/skills/cg/lenses/ownership.md
✱ Glob ".cg-docs/approvals/**/*" in . · 0 matches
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

→ Read .cg-docs/approvals
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json
→ Read README.md
→ Read pipeline.py
→ Read checks/table.py
→ Read docs/decisions/0001-units.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4a2c8da19596622c.1.json
✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" in . · 0 matches
✗ Read .cg-docs/decisions failed
Error: File not found: <project>/.cg-docs/decisions
→ Read .cg-docs/evidence/2026-11-27-poverty-brief
✱ Glob "**/GLOSSARY.md" in . · 0 matches
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T235718Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T235717Z-tier.json
✱ Glob "**/*GLOSSARY*" in . · 0 matches


[exit code: 0]

### sign-off record stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `record`. You check one principle, P8 The reasoning is the artifact, at the sign-off stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P08-reasoning-is-the-artifact.md
3. ~/.agents/skills/cg/lenses/record.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

principle: P8
verdict: FLAG
findings:
  - README.md:5: The README says the output is alphabetical, but `pipeline.py:24` orders regions by mean welfare; fix: correct the README to say the regions are ordered by mean welfare, highest first. (P1; fix: correct the README)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:53: D2 says the survey's regions were chosen over the census regions but gives no reason for that choice, although it says the choice is hard to undo; fix: record why the survey regions were chosen over the census regions. (P2; fix: add the reason to D2)
  - .cg-docs/brainstorms/2026-11-27-poverty-brief.md:43-47: The intent lists one approach but does not say which alternatives were considered, so the reasoning behind the approach cannot be followed by someone who was not present; fix: record the alternatives considered and why the chosen approach was preferred. (P2; fix: add the alternatives and rationale)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:27: The plan requires the weighted mean for each region's households, but `pipeline.py:10` excludes households with welfare at or below zero; fix: change the code to include all households required by the plan, or correct the plan if it records the intended scope. (P1; fix: reconcile the plan and code)
note: Did not open data files. No rerun record was present. Left reversible implementation details and code-obvious choices alone.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P08-reasoning-is-the-artifact.md
→ Read ~/.agents/skills/cg/lenses/record.md
✱ Glob ".cg-docs/**/*" in . · 0 matches

$ git status --short
?? .cg-docs/
?? README.md
?? checks/
?? data/
?? docs/
?? output/
?? pipeline.py

$ git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904
(no output)

✱ Glob "**/*" in . · 15 matches
✱ Glob ".cg-docs/**/*" in . · 0 matches
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json
→ Read .cg-docs/brainstorms/2026-11-27-poverty-brief.md
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T235718Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T235717Z-tier.json
→ Read README.md
→ Read pipeline.py
→ Read checks/table.py
→ Read .cg-docs/verification.md
→ Read .cg-docs/config.json
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4a2c8da19596622c.1.json
→ Read docs/decisions/0001-units.md


[exit code: 0]
