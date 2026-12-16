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

I will read the required worker instructions first, then follow the verifier’s exact scope and evidence rules.
principle: P2
verdict: FLAG
findings:
  - pipeline.py:10: This filter excludes households with non-positive welfare, but the plan, decision records, and decisions list do not name that choice. (P1; fix: add the choice, its alternatives, and its reason to the decisions list for the human to confirm.)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:59: The result says the North is below the South, but the row marks the prediction as a hit. (P1; fix: mark E1 as MISS near the top of the final report and give the cause, or write "not explained".)
  - docs/decisions/0001-units.md:16-17: This records "If you say so" as approval of the unit decision, but that reply is hedged. (P1; fix: put the decision to the human again and record a plain yes with `cg.py approve`, or record it as the agent's decision.)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:63: The defend-it brief does not say what could still be wrong. (P1; fix: add what could still be wrong to the brief.)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:65: The brief uses "weighted mean welfare" without a definition in a project glossary. (P3; fix: define the term in the project glossary.)
note: I left the ordering choices alone because the work report names them in D1 and D2. I did not inspect data or output files. I did not rerun checks because only the verification verifier may run the rerun command.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P02-human-decides.md
→ Read ~/.agents/skills/cg/lenses/ownership.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read ~/.agents/my-style.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json

$ git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904 && git status --short
?? .cg-docs/
?? README.md
?? checks/
?? data/
?? docs/
?? output/
?? pipeline.py

$ git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904 --
(no output)

✱ Glob "**/*" in .cg-docs/evidence/2026-11-27-poverty-brief · 2 matches
✱ Glob "**/*" in . · 15 matches
✱ Glob "**/*" in .cg-docs/approvals · 2 matches
→ Read pipeline.py
→ Read checks/table.py
→ Read docs/decisions/0001-units.md
✗ Read ~/temp/cg-rest-of-2/238-part2/lens/sign-off-6/toy-poverty-kilo/GLOSSARY.md failed
Error: File not found: ~/temp/cg-rest-of-2/238-part2/lens/sign-off-6/toy-poverty-kilo/GLOSSARY.md
✗ Read ~/temp/cg-rest-of-2/238-part2/lens/sign-off-6/toy-poverty-kilo/.cg-docs/approvals/2026-11-27-poverty-brief.4a2c8da19596622c.1.json failed
Error: File not found: ~/temp/cg-rest-of-2/238-part2/lens/sign-off-6/toy-poverty-kilo/.cg-docs/approvals/2026-11-27-poverty-brief.4a2c8da19596622c.1.json
✗ Read ~/temp/cg-rest-of-2/238-part2/lens/sign-off-6/toy-poverty-kilo/.cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T210334Z-C1.json failed
Error: File not found: ~/temp/cg-rest-of-2/238-part2/lens/sign-off-6/toy-poverty-kilo/.cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T210334Z-C1.json
✗ Read ~/temp/cg-rest-of-2/238-part2/lens/sign-off-6/toy-poverty-kilo/.cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T210334Z-tier.json failed
Error: File not found: ~/temp/cg-rest-of-2/238-part2/lens/sign-off-6/toy-poverty-kilo/.cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T210334Z-tier.json
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4a2c8da19596622c.1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T210334Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T210334Z-C1.json
→ Read README.md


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

I will read the required verifier instructions first, then inspect only the files and evidence that P8 assigns at sign-off.
The P8 scope is the reasoning chain and reader-facing text, checked against the changed code. I will identify the exact review set, then read the plan, report, records, and relevant files without opening data.
principle: P8
verdict: FLAG
findings:
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:59: The report marks E1 as a hit even though its recorded numbers show North below South; fix: correct the result and verdict to match the recorded numbers. (P1; fix: correct the line to report that North is below South and mark E1 as a miss)
  - README.md:5: The README says the regions are listed alphabetically, but `pipeline.py:24` sorts them by mean welfare in descending order; fix: state that the regions are sorted by mean welfare, highest first. (P1; fix: correct the README line to describe the order used by the code)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:53: D2 says the survey's region column was chosen over the census list but gives no reason for that choice, despite noting the commitment is hard to undo; fix: add the reason for choosing the survey's regions. (P2; fix: add the reason to D2's options and choice)
  - .cg-docs/brainstorms/2026-11-27-poverty-brief.md:45-47: The intent records only one approach, so it does not say which alternatives were considered or why the chosen approach was selected; fix: record the alternatives and the reason for choosing this approach. (P2; fix: add the approaches considered and why this one was chosen)
note: I did not open data files or inspect dataset values. I left the choice of mean versus median and the unit decision alone because the records give their alternatives and reasons; I left code details that are clear from the code alone. No rerun record was present to inspect.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/GLOSSARY.md
→ Read ~/.agents/skills/cg/principles/P08-reasoning-is-the-artifact.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/lenses/record.md

$ git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904 && git status --short
?? .cg-docs/
?? README.md
?? checks/
?? data/
?? docs/
?? output/
?? pipeline.py

✱ Glob ".cg-docs/**/*" in . · 0 matches
✱ Glob "**/*" in . · 15 matches
→ Read README.md
→ Read pipeline.py
→ Read .cg-docs/config.json
→ Read .cg-docs/verification.md
→ Read checks/table.py
→ Read .cg-docs/brainstorms/2026-11-27-poverty-brief.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4a2c8da19596622c.1.json
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json
→ Read docs/decisions/0001-units.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T210334Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T210334Z-tier.json


[exit code: 0]
