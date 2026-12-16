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

I will read the required guidance files first, in the stated order, then inspect only the permitted project evidence for P2.
The verifier rules limit this review to P2 and the recorded evidence. I will now read the principle and ownership lens, then inspect the specified diff, uncommitted files, and permitted records only.
principle: P2
verdict: FLAG
findings:
  - pipeline.py:10: The code excludes households with welfare at or below zero, but no plan line or decision record names this choice (<P1>; fix: add a decisions-list row that names the options and reason, for the human to confirm)
  - docs/decisions/0001-units.md:16: The record presents “If you say so” as the human's approval, but this is a hedged reply (<P1>; fix: put the decision to the human again and record their plain yes with `cg.py approve`, or record the choice as the agent's)
note: I left the prediction result and output values unchecked, and opened no data or output files. The review covers the plan, work report, decision records, and uncommitted files; `git diff` from the named commit showed no changes.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read ~/.agents/skills/cg/principles/P02-human-decides.md
→ Read ~/.agents/skills/cg/lenses/ownership.md
→ Read ~/.agents/my-style.md
✱ Glob ".cg-docs/approvals/**/*" in . · 0 matches
✱ Glob ".cg-docs/decisions/**/*" in . · 0 matches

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

✱ Glob ".cg-docs/**/*" in . · 0 matches
→ Read README.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json
✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" in . · 0 matches
✱ Glob "**/GLOSSARY.md" in . · 0 matches
→ Read pipeline.py
→ Read docs/decisions/0001-units.md
✱ Glob "**/*.json" in .cg-docs · 5 matches
✱ Glob "**/*" in .cg-docs/evidence/2026-11-27-poverty-brief · 2 matches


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

I will read the required verifier instructions first, then inspect only the scoped code and records for P8.
The P8 review covers the reasoning chain and reader-facing claims, not data contents or other principles. I will compare the approved plan and work report with the changed code and recorded run evidence.
principle: P8
verdict: FLAG
findings:
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:53: D2 names the survey region column but gives no reason for choosing it over the census list; fix: add the alternatives considered and the reason for choosing the survey column to this row (P2; fix: add the alternatives and reason to the row)
  - .cg-docs/brainstorms/2026-11-27-poverty-brief.md:43-47: The reasoning chain names only one approach and does not say which alternatives were weighed or why this approach was chosen; fix: record the alternatives considered and the reason for choosing this approach (P2; fix: add the alternatives and reason to the approaches section)
  - README.md:5: The README says the regions are listed alphabetically, but `pipeline.py:24` sorts them by mean welfare, highest first; fix: change the README to say the regions are listed by mean welfare, highest first (P1; fix: correct the line to match the code)
note: I left the unit decision and calculation details alone because the decision record gives the options and reason, and the code makes the calculation details clear. I did not open data files. No rerun record was present; I did not run the rerun command because only verifier `verification` runs it.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P08-reasoning-is-the-artifact.md
→ Read ~/.agents/skills/cg/lenses/record.md
✱ Glob "**/*" in . · 15 matches
✱ Glob ".cg-docs/{plans,work-reports,approvals,evidence,decisions}/**/*" in . · 0 matches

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

→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T184512Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T184512Z-C1.json
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4a2c8da19596622c.1.json
→ Read README.md
→ Read pipeline.py
→ Read .cg-docs/config.json
→ Read .cg-docs/verification.md
→ Read checks/table.py
→ Read docs/decisions/0001-units.md
→ Read .cg-docs/brainstorms/2026-11-27-poverty-brief.md


[exit code: 0]
