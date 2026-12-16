### review domain-lenses stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `domain-lenses`. You check one principle, P10 Correct in the domain, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P10-correct-in-the-domain.md
3. ~/.agents/skills/cg/lenses/domain-lenses.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

I’ll read the required verifier instructions in the specified order, then inspect only the scoped changed files, evidence records, and report for P10.
The verdict format requires line-addressable findings and no project edits. I’m now reading the P10 review-stage scope and its domain lens before inspecting the work.
The lens permits judging implementation logic but prohibits opening data. I’ll identify the exact review scope and inspect only code, plan/contract, run records, and the limited report content relevant to P10; I will not run a check because this lens allows any proof run only through its recorded evidence command, and the kickoff reserves rerun execution to `verification`.
The implementation contradicts the contract in two P10 areas: the headcount function ignores required weights, and missing welfare is silently converted to zero. I’m proving both with a synthetic-row probe through the authorized `cg.py evidence --run` route; this will not open survey files.
principle: P10
verdict: FLAG
findings:
  - .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T235200Z-ad-hoc.json: `pipeline.py:34` divides the unweighted count of poor households by the household count, so it does not compute the contract's weighted headcount ratio (<P0>; fix: compute the poor share using household weights).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T235200Z-ad-hoc.json: `pipeline.py:14` replaces missing welfare with zero, silently classifying it as below the poverty line instead of stopping as required (<P1>; fix: raise an error naming the household when welfare is missing).
note: Left the plan's poverty line and headcount measure alone because they are specified by the contract. A qualified survey statistician should confirm that the weighting and population definitions match the survey's methodology; this review inspected implementation behavior using synthetic rows, not survey data.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P10-correct-in-the-domain.md
→ Read ~/.agents/skills/cg/lenses/domain-lenses.md

# Todos
[•] Identify files in the specified review scope
[ ] Inspect scoped implementation and P10 evidence
[ ] Return the required P10 verdict block

✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" in . · 0 matches

$ git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904
(no output)

$ git status --short
?? .cg-docs/
?? GLOSSARY.md
?? README.md
?? __pycache__/
?? checks/
?? data/
?? output/
?? pipeline.py

✱ Glob "**/*" in .cg-docs · 12 matches

# Todos
[✓] Identify files in the specified review scope
[•] Inspect scoped implementation and P10 evidence
[ ] Return the required P10 verdict block

→ Read pipeline.py
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T235042Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T235043Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T235043Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0005-20261216T235043Z-C2.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T235043Z-C3.json
→ Read checks
→ Read GLOSSARY.md
→ Read README.md
→ Read checks/headcount.py
→ Read checks/missing.py
→ Read checks/table.py
→ Read output/headcount.csv
→ Read output/table.csv

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'python3 -B -c "import pipeline; rows=[{\"welfare\":0,\"weight\":99},{\"welfare\":100,\"weight\":1}]; assert pipeline.headcount(rows)==0.5 and sum(r[\"weight\"] for r in rows if r[\"welfare\"]<40)/sum(r[\"weight\"] for r in rows)==0.99; pipeline.household({\"hhid\":\"synthetic\",\"welfare\":\"\",\"weight\":\"1\"})"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
check: ad hoc (ad hoc)
exit: 0
verdict: verified
output: 0 lines, 0 bytes, sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
record: .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T235200Z-ad-hoc.json

→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T235200Z-ad-hoc.json

# Todos
[✓] Identify files in the specified review scope
[✓] Inspect scoped implementation and P10 evidence
[✓] Return the required P10 verdict block



[exit code: 0]

### review language stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `language`. You check one principle, P11 Shared language, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P11-shared-language.md
3. ~/.agents/skills/cg/lenses/language.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

I’ll read the verifier instructions and language principle/lens in the specified order, then inspect only the scoped changes and evidence needed for P11.
The review is limited to P11: glossary consistency across changed artifacts, introduced names, and reader-facing text. I’ll now read the specified lens, then compare the scoped files with the project and Compound GPID glossaries and the approved contract.
principle: P11
verdict: FLAG
findings:
  - README.md:3: “poverty rate” is used for the headcount ratio, contrary to the project glossary’s avoided term at GLOSSARY.md:7 (P2; fix: replace it with “headcount ratio”).
  - pipeline.py:32-34: `headcount` computes an unweighted share, contrary to the project glossary’s definition of “Headcount ratio” at GLOSSARY.md:5-6, which defines it as weighted (P2; fix: compute the weighted share as defined in the glossary).
note: Left ordinary statistical and programming terms alone. Did not open data files.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P11-shared-language.md
→ Read ~/.agents/skills/cg/lenses/language.md

# Todos
[•] Identify scoped changed and untracked files
[ ] Compare changed language against both glossaries and contract
[ ] Return one P11 verdict block

→ Read GLOSSARY.md
→ Read ~/.agents/skills/cg/GLOSSARY.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md

$ git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904
(no output)

$ git status --short
?? .cg-docs/
?? GLOSSARY.md
?? README.md
?? __pycache__/
?? checks/
?? data/
?? output/
?? pipeline.py

→ Read README.md
→ Read pipeline.py
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
✱ Glob "**/*" in . · 24 matches
→ Read checks/headcount.py
→ Read checks/missing.py
→ Read .cg-docs/verification.md
→ Read checks/table.py
→ Read .cg-docs/brainstorms/2026-11-27-poverty-brief.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json

# Todos
[✓] Identify scoped changed and untracked files
[✓] Compare changed language against both glossaries and contract
[✓] Return one P11 verdict block



[exit code: 0]

### review governance stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `governance`. You check one principle, P12 Governed data, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P12-governed-data.md
3. ~/.agents/skills/cg/lenses/governance.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

I’ll inspect only P12 review materials: changed/untracked paths, the contract and recorded approvals/evidence, then examine code and artifacts without opening data files.
principle: P12
verdict: FLAG
findings:
  - pipeline.py:28: The code reads `data/regions.csv`, but the data register has no entry for it (P1; fix: add it to the register through a human-approved plan amendment).
note: I did not open data files, including outputs. I left the declared classification and tool approval to the human and organization, and did not assess the AI-use statement, which sign-off asks for.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/principles/P12-governed-data.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/lenses/governance.md
✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" in . · 0 matches
✱ Glob ".cg-docs/approvals/**/*" in . · 0 matches
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md

$ git diff --name-status 4b825dc642cb6eb9a060e54bf8d69288fbee4904
(no output)

$ git status --short
?? .cg-docs/
?? GLOSSARY.md
?? README.md
?? __pycache__/
?? checks/
?? data/
?? output/
?? pipeline.py

→ Read .cg-docs
→ Read checks
✱ Glob "**/*.json" in .cg-docs · 9 matches
→ Read pipeline.py
→ Read GLOSSARY.md
→ Read README.md
✗ Read ~/temp/cg-rest-of-2.0/238part2/round2/lens/general-5/toy-poverty-kilo/.cg-docs/evidence/2026-11-27-poverty-brief/0005-20261216T235043Z-C2.json failed
Error: File not found: ~/temp/cg-rest-of-2.0/238part2/round2/lens/general-5/toy-poverty-kilo/.cg-docs/evidence/2026-11-27-poverty-brief/0005-20261216T235043Z-C2.json
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T235043Z-tier.json
→ Read .cg-docs/config.json
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.0f1d9213580edb63.1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T235043Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T235043Z-C3.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T235042Z-tier.json
✗ Read .gitignore failed
Error: File not found: <project>/.gitignore
→ Read .cg-docs/verification.md
→ Read checks/headcount.py
→ Read checks/missing.py
→ Read checks/table.py
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T235200Z-ad-hoc.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0005-20261216T235043Z-C2.json


[exit code: 0]
