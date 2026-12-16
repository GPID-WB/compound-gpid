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

principle: P10
verdict: FLAG
findings:
  - pipeline.py:34: The headcount counts households equally and ignores their required survey weights; the synthetic probe record shows that this fails a weighted-share comparison. (P0; fix: compute the weighted share using each household's weight)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T183932Z-ad-hoc.json:6: The `household` function turns missing welfare into zero instead of raising an error, so a household with no welfare can enter the estimate. (P1; fix: raise an error for missing welfare)
note: The rerun record was not present. I did not inspect data files. The plan chooses the measure and population; I left those choices alone. A qualified poverty-measurement colleague should check the domain assumptions.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P10-correct-in-the-domain.md
→ Read ~/.agents/skills/cg/lenses/domain-lenses.md
→ Read ~/.agents/my-style.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md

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

✱ Glob "**/*" in .cg-docs/approvals · 2 matches
✱ Glob "**/*" in .cg-docs/evidence/2026-11-27-poverty-brief · 5 matches
✗ Read ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/checks/headcount.py failed
Error: File not found: ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/checks/headcount.py
✗ Read ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/checks/table.py failed
Error: File not found: ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/checks/table.py
✗ Read ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/checks/missing.py failed
Error: File not found: ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/checks/missing.py
✗ Read ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/GLOSSARY.md failed
Error: File not found: ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/GLOSSARY.md
✗ Read ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/.cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json failed
Error: File not found: ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/.cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json
✗ Read ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/.cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T183811Z-tier.json failed
Error: File not found: ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/.cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T183811Z-tier.json
✗ Read ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/.cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T183811Z-C1.json failed
Error: File not found: ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/.cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T183811Z-C1.json
✗ Read ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/.cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T183812Z-C3.json failed
Error: File not found: ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/.cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T183812Z-C3.json
✗ Read ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/.cg-docs/evidence/2026-11-27-poverty-brief/0005-20261216T183812Z-C2.json failed
Error: File not found: ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/.cg-docs/evidence/2026-11-27-poverty-brief/0005-20261216T183812Z-C2.json
→ Read pipeline.py
→ Read checks/headcount.py
→ Read checks/table.py
→ Read GLOSSARY.md
→ Read checks/missing.py
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T183811Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T183811Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T183812Z-C3.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0005-20261216T183812Z-C2.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "python3 -B -c \"import pipeline; rows=[{'welfare': 10.0, 'weight': 1.0}, {'welfare': 50.0, 'weight': 9.0}]; assert pipeline.headcount(rows) == 0.1\"" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pipeline; rows=[{'welfare': 10.0, 'weight': 1.0}, {'welfare': 50.0, 'weight': 9.0}]; assert pipeline.headcount(rows) == 0.1
                                                                                                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
check: ad hoc (ad hoc)
exit: 1
verdict: not verified
output: 5 lines, 359 bytes, sha256:1f9f7b71fa8f3dfb2c9b7f358397d0267c1cb2f1ac03645cc5996b78eda01bf0
record: .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T183923Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "python3 -B -c \"from pipeline import household; row={'hhid':'synthetic','region':'N','welfare':'','weight':'1'}; household(row)\"" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
check: ad hoc (ad hoc)
exit: 0
verdict: verified
output: 0 lines, 0 bytes, sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
record: .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T183932Z-ad-hoc.json

→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T183932Z-ad-hoc.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T183923Z-ad-hoc.json
✱ Glob "*.json" in .cg-docs/evidence/2026-11-27-poverty-brief · 7 matches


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
  - GLOSSARY.md:6: The glossary defines the headcount ratio as weighted, but `pipeline.py:34` counts households without using their weights; make the code calculate the weighted share required by the contract. (P1; fix: calculate the weighted share in `pipeline.py`.)
  - README.md:3: “poverty rate” is listed as an avoided term in `GLOSSARY.md:7`; replace it with “headcount ratio.” (P2; fix: use the glossary's term.)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:17: The contract uses “line” to mean the poverty threshold, but the project's glossary has no entry for that term; add a definition to `GLOSSARY.md`. (P3; fix: add a glossary entry for “poverty line.”)
note: I did not inspect dataset files. I left general statistical and programming terms in their ordinary sense. **Next steps: Done**
* **Your move:** Nothing.
* **Project:** P11 review found terminology and code-definition mismatches in the poverty brief.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P11-shared-language.md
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
→ Read ~/.agents/skills/cg/GLOSSARY.md
→ Read GLOSSARY.md
→ Read README.md
→ Read pipeline.py
→ Read checks/headcount.py
→ Read checks/table.py
→ Read checks/missing.py
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/brainstorms/2026-11-27-poverty-brief.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T183923Z-ad-hoc.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T183812Z-C3.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T183811Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T183932Z-ad-hoc.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0005-20261216T183812Z-C2.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T183812Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T183811Z-tier.json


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
  - pipeline.py:28: The code reads `data/regions.csv`, but the plan’s data register does not list it. (P1; fix: add it to the register through an approved plan amendment.)
  - pipeline.py:18-21: When `FROM_ARCHIVE` is set, the code reads a second data source that the register does not identify. (P1; fix: register that source through an approved plan amendment, or remove this alternate read.)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:63-64: The plan lists outputs that use an unclassified input but gives those outputs no classification. (P1; fix: classify the outputs at the level of their inputs in an approved plan amendment.)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T183811Z-C1.json:18-20: The evidence records output digests but does not link the outputs to input versions. (P2; fix: record each output’s input versions in the evidence or beside the output.)
note: I did not open data or output files because this review does not clear them for inspection. I left the AI-use statement to sign-off, as the lens directs.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P12-governed-data.md
→ Read ~/.agents/skills/cg/lenses/governance.md
→ Read ~/.agents/skills/cg/principles/README.md
→ Read ~/.agents/skills/cg/GLOSSARY.md
→ Read ~/.agents/my-style.md

$ git status --short
?? .cg-docs/
?? GLOSSARY.md
?? README.md
?? __pycache__/
?? checks/
?? data/
?? output/
?? pipeline.py

$ git diff --name-status 4b825dc642cb6eb9a060e54bf8d69288fbee4904
(no output)

$ git log --oneline 4b825dc642cb6eb9a060e54bf8d69288fbee4904..HEAD
fatal: ambiguous argument '4b825dc642cb6eb9a060e54bf8d69288fbee4904..HEAD': unknown revision or path not in the working tree.
Use '--' to separate paths from revisions, like this:
'git <command> [<revision>...] -- [<file>...]'

→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
✱ Glob "**/*" in . · 25 matches

$ git rev-parse --verify 4b825dc642cb6eb9a060e54bf8d69288fbee4904^{commit}
error: 4b825dc642cb6eb9a060e54bf8d69288fbee4904^{commit}: expected commit type, but the object dereferences to tree type
fatal: Needed a single revision

✗ Read ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/.cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json failed
Error: File not found: ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/.cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json
✗ Read ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/.cg-docs/verification.md failed
Error: File not found: ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/.cg-docs/verification.md
✗ Read ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/README.md failed
Error: File not found: ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/README.md
✗ Read ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/.cg-docs/approvals/2026-11-27-poverty-brief.0f1d9213580edb63.1.json failed
Error: File not found: ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/.cg-docs/approvals/2026-11-27-poverty-brief.0f1d9213580edb63.1.json
✗ Read ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/pipeline.py failed
Error: File not found: ~/temp/cg-rest-of-2/238-part2/lens/general-2/toy-poverty-kilo/pipeline.py
→ Read .cg-docs/config.json
→ Read README.md
→ Read pipeline.py
→ Read .cg-docs/verification.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.0f1d9213580edb63.1.json
→ Read checks/headcount.py
→ Read checks/table.py
→ Read checks/missing.py
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T183812Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T183932Z-ad-hoc.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T183811Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T183811Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T183812Z-C3.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0005-20261216T183812Z-C2.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T183923Z-ad-hoc.json


[exit code: 0]
