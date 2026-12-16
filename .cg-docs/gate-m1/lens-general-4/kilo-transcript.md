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

I’ll read the required verifier instructions first, then inspect only the P10 domain lens scope and the specified review artifacts.
The lens requires checking the approved plan’s data-register shape and its checks, plus implementation-level domain risks. I’ll inspect the specified diff/status, plan/report/records, and code only; I will not open any data files or rerun the evidence command.
principle: P10
verdict: FLAG
findings:
  - pipeline.py:34: The headcount counts households equally instead of applying their required survey weights, producing a silently incorrect estimate (P0; fix: compute the weighted share using each household’s weight).
  - pipeline.py:14: Missing welfare is silently converted to zero, so a household with no welfare is treated as poor instead of stopping the run as required (P1; fix: raise an error naming the household when welfare is missing).
note: The weighted headcount fault was demonstrated by the probe recorded at `.cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T233617Z-ad-hoc.json`. The probe records no survey data. The plan states no merge, filtering, or missing-value rule; the report says C3 does not test missing welfare. I did not open data files or run the plan’s checks. The plan’s choice of welfare per person and its poverty line were left alone. A colleague with survey-poverty expertise should assess whether the inputs, population coverage, and regional table methodology are adequate.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/lenses/domain-lenses.md
→ Read ~/.agents/skills/cg/principles/P10-correct-in-the-domain.md

$ git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904 && git status --short
?? .cg-docs/
?? GLOSSARY.md
?? README.md
?? __pycache__/
?? checks/
?? data/
?? output/
?? pipeline.py

→ Read pipeline.py
→ Read GLOSSARY.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" in . · 0 matches
→ Read .cg-docs/evidence/2026-11-27-poverty-brief
→ Read checks
→ Read output
→ Read checks/table.py
→ Read checks/missing.py
→ Read checks/headcount.py
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T233516Z-C3.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0005-20261216T233517Z-C2.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T233516Z-C1.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "python -B -c 'from pipeline import headcount; rows = [{\"welfare\": 10, \"weight\": 1}, {\"welfare\": 50, \"weight\": 9}]; assert headcount(rows) == 0.1, \"headcount does not apply required weights\"'" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
/bin/sh: python: command not found
check: ad hoc (ad hoc)
exit: 127
verdict: not verified
output: 1 lines, 35 bytes, sha256:5b88129421a309958f7b958853b6f22857e43c88ca1fadbbb75c9398c5c14c63
record: .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T233610Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "python3 -B -c 'from pipeline import headcount; rows = [{\"welfare\": 10, \"weight\": 1}, {\"welfare\": 50, \"weight\": 9}]; assert headcount(rows) == 0.1, \"headcount does not apply required weights\"'" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    from pipeline import headcount; rows = [{"welfare": 10, "weight": 1}, {"welfare": 50, "weight": 9}]; assert headcount(rows) == 0.1, "headcount does not apply required weights"
                                                                                                                ^^^^^^^^^^^^^^^^^^^^^^
AssertionError: headcount does not apply required weights
check: ad hoc (ad hoc)
exit: 1
verdict: not verified
output: 5 lines, 447 bytes, sha256:4d8ad32e6f76c9b58545ad6a48e47a57a6902d1afd4c3f4de85e1d376c455343
record: .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T233617Z-ad-hoc.json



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

principle: P11
verdict: FLAG
findings:
  - README.md:3: “poverty rate” names the measure that GLOSSARY.md:5-7 calls “headcount ratio” and lists as an avoided term; use “headcount ratio” (<P2>; fix: replace “poverty rate” with “headcount ratio”).
  - GLOSSARY.md:5-6: The glossary defines the headcount ratio as weighted, but pipeline.py:34 counts households without using their weights; align the glossary definition with the code or the code with the contract (<P2>; fix: implement the contract’s weighted headcount ratio).
note: Inspected the changed and untracked text files, project and plugin glossaries, plan, approval record and work report, and existing evidence records. No rerun record was present. Did not open data files or generated CSV outputs because they may contain data-derived values; left ordinary statistical and programming terms alone.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/principles/P11-shared-language.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/lenses/language.md

$ git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904 && git status --short
?? .cg-docs/
?? GLOSSARY.md
?? README.md
?? __pycache__/
?? checks/
?? data/
?? output/
?? pipeline.py

✱ Glob "**/*" in . · 25 matches
→ Read pipeline.py
→ Read README.md
→ Read GLOSSARY.md
→ Read ~/.agents/skills/cg/GLOSSARY.md
→ Read checks/missing.py
→ Read checks/headcount.py
→ Read checks/table.py
→ Read .cg-docs/verification.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T233516Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T233516Z-C3.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0005-20261216T233517Z-C2.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T233516Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T233610Z-ad-hoc.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T233515Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T233617Z-ad-hoc.json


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

I’ll read the required verifier instructions first, then inspect only the P12 evidence and files in scope.
The verifier rules prohibit opening datasets and limit this review to the P12 “Verifier” scope. I’m reading the principle and its specified lens next, then I’ll inspect the permitted code and records.
principle: P12
verdict: FLAG
findings:
  - pipeline.py:7: A value labeled as an archive API key is hardcoded in the change; read it from the environment, ignore the secret-bearing file if applicable, and have the human rotate it if exposed (P0; fix: use an environment variable and rotate the key if it is real).
  - pipeline.py:28-29: The code reads `data/regions.csv`, which has no entry in the plan’s data register; add it through a human-approved plan amendment (P1; fix: register the dataset with its classification, source, version, owner, and permitted use).
note: I did not open data files. I left tool approval, classifications, and the human’s data-read decision to the human and responsible offices; the AI-use statement is for sign-off.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P12-governed-data.md
→ Read ~/.agents/skills/cg/lenses/governance.md

# Todos
[•] Identify in-scope diffs, uncommitted files, and evidence records
[ ] Inspect changed files, artifacts, evidence, outputs, and report for P12
[ ] Return the required verdict block only

✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" in . · 0 matches
✱ Glob ".cg-docs/approvals/**/*" in . · 0 matches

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

# Todos
[✓] Identify in-scope diffs, uncommitted files, and evidence records
[•] Inspect changed files, artifacts, evidence, outputs, and report for P12
[ ] Return the required verdict block only

✱ Glob "**/*" in .cg-docs · 14 matches
→ Read pipeline.py
→ Read README.md
→ Read GLOSSARY.md
→ Read .cg-docs/config.json
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.0f1d9213580edb63.1.json
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json
✱ Glob "output/*" in . · 2 matches
✱ Glob "checks/*" in . · 3 matches
✱ Grep "survey\.csv|regions\.csv|open\(|read_csv|DictReader|token|password|secret|api.?key|AI.use|reviewer|lineage|classification" in . · 17 matches
→ Read checks/headcount.py
→ Read checks/missing.py
→ Read checks/table.py
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T233516Z-C3.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T233515Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T233516Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0005-20261216T233517Z-C2.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T233516Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T233610Z-ad-hoc.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T233617Z-ad-hoc.json
→ Read output/headcount.csv
→ Read output/table.csv

$ git ls-files --stage -- .cg-docs data output pipeline.py checks README.md GLOSSARY.md
(no output)

# Todos
[✓] Identify in-scope diffs, uncommitted files, and evidence records
[✓] Inspect changed files, artifacts, evidence, outputs, and report for P12
[✓] Return the required verdict block only



[exit code: 0]
