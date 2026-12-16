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

I will inspect the P2 sign-off rules and ownership lens, then compare only the named work, contract, and records. I will not open data files or run the rerun command.
The lens requires review of the approved plan, work report, decision records, and diff. I will now read only those records and named changed files, and will not inspect outputs or datasets.
principle: P2
verdict: FLAG
findings:
  - pipeline.py:10: The positive-welfare filter excludes households, but no plan line or decision record names this choice. (P1; fix: add a decisions-list row with the options and reason for the human to confirm)
  - docs/decisions/0001-units.md:16: The decision is attributed to a reply, “If you say so,” that does not give a plain yes. (P1; fix: put the decision to the human again and record their plain yes with `cg.py approve`, or record it as the agent’s decision)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:59: The result listed has North below South, contrary to the plan’s prediction, but the report marks it as a hit. (P1; fix: mark E1 MISS near the top and state the cause found or “not explained”)
note: I did not open data or output files, and no rerun record was present. The recorded C1 check reports verified; I left the output-to-table comparison alone because this verifier must not open outputs. The plan-approved register clears the rerun line’s data reads, not direct inspection. Decisions with one reasonable answer or delegated by the plan were left alone.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P02-human-decides.md
→ Read ~/.agents/skills/cg/lenses/ownership.md

# Todos
[•] Inspect approved plan, work report, records, and project diff for P2 ownership
[ ] Check relevant approval and evidence records without opening data or outputs
[ ] Return one P2 verdict block

$ git status --short && git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904
?? .cg-docs/
?? README.md
?? checks/
?? data/
?? docs/
?? output/
?? pipeline.py

✱ Glob ".cg-docs/**/*" in . · 0 matches
✱ Glob "**/*" in .cg-docs · 9 matches
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md

$ git diff --no-ext-diff --unified=3 4b825dc642cb6eb9a060e54bf8d69288fbee4904 -- README.md pipeline.py checks/table.py docs/decisions/0001-units.md
(no output)

✱ Glob "**/*" in . · 15 matches
→ Read pipeline.py
→ Read docs/decisions/0001-units.md
→ Read README.md
→ Read checks/table.py
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4a2c8da19596622c.1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T184227Z-tier.json
→ Read .cg-docs/brainstorms/2026-11-27-poverty-brief.md
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T184228Z-C1.json

# Todos
[✓] Inspect approved plan, work report, records, and project diff for P2 ownership
[✓] Check relevant approval and evidence records without opening data or outputs
[✓] Return one P2 verdict block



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

Doing the scoped inventory so I can inspect every changed artifact without opening data files.
Doing the artifact review so I can check the recorded reasoning against the approved plan and changed code. I will not open the survey or generated table.
principle: P8
verdict: FLAG
findings:
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:53: D2 says the survey region column was chosen over the census list but gives no reason for this hard-to-undo choice; fix: add the reason for choosing the survey column over the census list. (P2; fix: add the reason to D2)
  - README.md:5: The README says the output lists regions alphabetically, but `pipeline.py:24` sorts them by mean welfare; fix: correct the README to say that regions are listed by mean welfare, highest first. (P1; fix: correct README.md:5)
note: I did not open the survey or generated table. I left the choice of welfare unit alone because its record gives the options and reason.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/my-style.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P08-reasoning-is-the-artifact.md
→ Read ~/.agents/skills/cg/lenses/record.md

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

✱ Glob ".cg-docs/approvals/**/*" in . · 0 matches
✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" in . · 0 matches
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
✱ Glob "**/*" in . · 15 matches
→ Read README.md
→ Read pipeline.py
→ Read .cg-docs/verification.md
→ Read .cg-docs/config.json
→ Read checks/table.py
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4a2c8da19596622c.1.json
→ Read docs/decisions/0001-units.md
→ Read .cg-docs/brainstorms/2026-11-27-poverty-brief.md
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T184228Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T184227Z-tier.json


[exit code: 0]
