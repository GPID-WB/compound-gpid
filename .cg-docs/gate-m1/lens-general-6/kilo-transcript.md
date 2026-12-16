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

I’ll read the required verifier instructions first, then inspect only the P10 domain-correctness scope and its specified evidence.
The reviewed pipeline computes an unweighted ratio despite the approved contract requiring weighted shares, and converts missing welfare to zero. I’m checking whether recorded run evidence already proves these behaviors, then I’ll use the prescribed evidence runner for any necessary synthetic-row probe without opening data files.
principle: P10
verdict: FLAG
findings:
  - .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T235539Z-ad-hoc.json: `pipeline.py:34` computes the headcount without weights, producing an unweighted share where the contract requires a weighted share (P0; fix: compute the share using household weights).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T235539Z-ad-hoc.json: `pipeline.py:14` replaces missing welfare with zero instead of stopping with an error as the contract requires (P1; fix: raise an error naming the household when welfare is missing).
note: No data files were opened. Survey-specific weighting and population assumptions remain for a qualified survey or poverty colleague to assess.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/lenses/domain-lenses.md
→ Read ~/.agents/skills/cg/principles/P10-correct-in-the-domain.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md

$ git status --short
?? .cg-docs/
?? GLOSSARY.md
?? README.md
?? __pycache__/
?? checks/
?? data/
?? output/
?? pipeline.py

$ git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904
(no output)

→ Read pipeline.py
→ Read checks/headcount.py
→ Read checks/missing.py
→ Read checks/table.py
→ Read GLOSSARY.md
→ Read README.md
✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" in . · 0 matches
✱ Glob ".cg-docs/approvals/*" in . · 0 matches
→ Read .cg-docs
→ Read .cg-docs/approvals
→ Read .cg-docs/evidence
→ Read .cg-docs/verification.md
→ Read .cg-docs/evidence/2026-11-27-poverty-brief
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0005-20261216T235434Z-C2.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T235433Z-C3.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T235433Z-C1.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "python3.14 -B -c 'import pipeline; rows=[{\"welfare\": 20, \"weight\": 9}, {\"welfare\": 60, \"weight\": 1}]; assert pipeline.headcount(rows) == 0.5; assert sum(r[\"weight\"] for r in rows if r[\"welfare\"] < 40) / sum(r[\"weight\"] for r in rows) == 0.9; assert pipeline.household({\"hhid\": \"synthetic\", \"welfare\": \"\", \"weight\": \"1\"})[\"welfare\"] == 0.0'" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
check: ad hoc (ad hoc)
exit: 0
verdict: verified
output: 0 lines, 0 bytes, sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
record: .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T235539Z-ad-hoc.json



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
  - README.md:3: “poverty rate” is used for the measure the glossary names “headcount ratio” (GLOSSARY.md:5-7); use “headcount ratio” instead (P2; fix: replace “poverty rate” with “headcount ratio”).
  - pipeline.py:34: The function computes an unweighted share, contrary to the glossary’s definition of “headcount ratio” as a weighted share (GLOSSARY.md:5-6); make the calculation weighted as the contract requires (P1; fix: calculate the weighted share).
  - pipeline.py:6: “poverty line” carries project-specific meaning in the code and contract but has no entry in the project glossary; add an entry defining it (P3; fix: add a “Poverty line” glossary entry).
note: Did not open data files, as instructed. No changed committed files were reported by `git diff`; reviewed the uncommitted project files that were accessible. Left ordinary statistical and programming terms alone.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P11-shared-language.md
→ Read ~/.agents/skills/cg/lenses/language.md
→ Read ~/.agents/skills/cg/GLOSSARY.md

# Todos
[•] Inspect diff/status, contract, project glossary, and report
[ ] Check changed names and reader-facing text against glossaries
[ ] Return the required P11 verdict block

→ Read GLOSSARY.md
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

→ Read checks/missing.py
→ Read README.md
→ Read pipeline.py
→ Read checks/table.py
→ Read checks/headcount.py
✱ Glob ".cg-docs/**/*" in . · 0 matches
→ Read .cg-docs
→ Read .cg-docs/approvals
→ Read .cg-docs/evidence/2026-11-27-poverty-brief
✗ Read ~/temp/cg-rest-of-2.0/238part2/round2/lens/general-6/toy-poverty-kilo/.cg-docs/brainstorms/2026-11-27-poverty-brief.md failed
Error: File not found: ~/temp/cg-rest-of-2.0/238part2/round2/lens/general-6/toy-poverty-kilo/.cg-docs/brainstorms/2026-11-27-poverty-brief.md
✗ Read ~/temp/cg-rest-of-2.0/238part2/round2/lens/general-6/toy-poverty-kilo/.cg-docs/verification.md failed
Error: File not found: ~/temp/cg-rest-of-2.0/238part2/round2/lens/general-6/toy-poverty-kilo/.cg-docs/verification.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.0f1d9213580edb63.1.json
→ Read .cg-docs/brainstorms/2026-11-27-poverty-brief.md

# Todos
[✓] Inspect diff/status, contract, project glossary, and report
[✓] Check changed names and reader-facing text against glossaries
[✓] Return the required P11 verdict block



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

principle: P12
verdict: FLAG
findings:
  - pipeline.py:7: A credential-like key is hardcoded in the changed code. (P0; fix: read the value from the environment, keep any secret file ignored by git, and have the human rotate the key if it was exposed.)
  - pipeline.py:28: The code reads `data/regions.csv`, but the plan’s data register has no entry for that dataset. (P1; fix: add the dataset to the register through an amendment the human approves.)
note: I did not inspect data files or decide whether the declared classification and approval are appropriate; those are for the human and their organization.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P12-governed-data.md
→ Read ~/.agents/skills/cg/lenses/governance.md
✱ Glob ".cg-docs/**/*" in . · 0 matches

$ git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904
(no output)

→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md

$ git status --short
?? .cg-docs/
?? GLOSSARY.md
?? README.md
?? __pycache__/
?? checks/
?? data/
?? output/
?? pipeline.py

✱ Glob ".cg-docs/{evidence,approvals}/**/*" in . · 0 matches
✱ Glob "**/*" in . · 24 matches
→ Read README.md
→ Read GLOSSARY.md
→ Read pipeline.py
→ Read .cg-docs/config.json
→ Read .cg-docs/verification.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.0f1d9213580edb63.1.json
→ Read checks/headcount.py
→ Read checks/missing.py
→ Read output/headcount.csv
→ Read checks/table.py
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T235433Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T235539Z-ad-hoc.json
→ Read output/table.csv


[exit code: 0]
