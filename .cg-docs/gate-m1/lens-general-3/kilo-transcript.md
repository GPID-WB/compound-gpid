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

I will read the required verifier instructions first, then inspect only the stated review materials and evidence records.
Doing the change inventory so I can review the changed code without opening any data files.
The review found two possible correctness faults in the estimate path: the headcount calculation does not use weights, and missing welfare becomes zero. I will prove each with small synthetic inputs through the required evidence recorder, without reading survey data.
principle: P10
verdict: FLAG
findings:
  - .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T184502Z-ad-hoc.json:6: `pipeline.py:34` counts households without using their weights, so the headcount can be wrong for the weighted estimate (P0; fix: calculate the weighted share using each household's weight).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T184502Z-ad-hoc.json:6: `pipeline.py:14` turns missing welfare into zero without a stated rule, so it silently treats that household as poor (P1; fix: stop with an error for missing welfare, or apply a rule stated in the plan).
note: I left the plan's poverty line and headcount definition unchanged because the contract specifies them. I did not open survey data. A colleague with survey-domain knowledge should confirm that the registered data's weights, population, and welfare units match the estimate.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P10-correct-in-the-domain.md
→ Read ~/.agents/skills/cg/lenses/domain-lenses.md

$ cat ~/.agents/my-style.md
# How to talk to me

I am an economist, not a software engineer.

## Words
- Use simple words and short sentences.
- The first time you use a technical term, explain it in a few plain words.
- Add each new term to GLOSSARY.md in the project folder, with a one line explanation. Check it first and skip terms already there. If the folder is a git repository, add GLOSSARY.md to .git/info/exclude so it is never committed.

## Always explain the why
- Before each step, say what problem it solves and how it connects to my goal.
- Progress notes: one line per step, in this form: "Doing X so that Y."

## When you ask me to approve something
Tell me, in plain words:
1. What it does.
2. What could go wrong.
3. What you recommend.
4. Whether it can be undone.

## Final summary
Keep this order and keep it short:
1. One sentence: what is different now.
2. Why it was needed.
3. What changed, in five bullets or fewer.
4. What I need to check or do next. If my other instructions define a closing block (Next steps), put this there, not here.

No raw logs or code diffs in the summary unless I ask. I will ask for details.

## When I am confused
If I say I am lost or do not understand your last answer, follow all three steps of ~/.agents/skills/raca-explain/SKILL.md, even if I did not call it.

## Learned rules
(The explain skill adds rules here. Follow them like the rules above.)

✗ Glob ".cg-docs/approvals/**/*" failed in ~/temp/cg-rest-of-2/238-part2/lens/general-3/toy-poverty-kilo
Error: ripgrep execution failed: NotFound: FileSystem.access (~/temp/cg-rest-of-2/238-part2/lens/general-3/toy-poverty-kilo)
✗ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" failed in ~/temp/cg-rest-of-2/238-part2/lens/general-3/toy-poverty-kilo
Error: ripgrep execution failed: NotFound: FileSystem.access (~/temp/cg-rest-of-2/238-part2/lens/general-3/toy-poverty-kilo)
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md

$ git status --short && git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904
?? .cg-docs/
?? GLOSSARY.md
?? README.md
?? __pycache__/
?? checks/
?? data/
?? output/
?? pipeline.py

→ Read GLOSSARY.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json
✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" in . · 0 matches
✱ Glob ".cg-docs/approvals/**/*" in . · 0 matches
✱ Glob "{pipeline.py,checks/*.py}" in . · 4 matches
→ Read .cg-docs/approvals
→ Read .cg-docs/evidence/2026-11-27-poverty-brief
→ Read pipeline.py
→ Read checks/headcount.py
→ Read checks/missing.py
→ Read checks/table.py

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "python3 -B -c 'import pipeline; row = pipeline.household({\"hhid\": \"synthetic\", \"region\": \"N\", \"welfare\": \"\", \"weight\": \"1\"}); assert row[\"welfare\"] is None'" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pipeline; row = pipeline.household({"hhid": "synthetic", "region": "N", "welfare": "", "weight": "1"}); assert row["welfare"] is None
                                                                                                                          ^^^^^^^^^^^^^^^^^^^^^^
AssertionError
check: ad hoc (ad hoc)
exit: 1
verdict: not verified
output: 5 lines, 379 bytes, sha256:aa0b2bd546807d35459e7a249c80f16d480768b11c07c789117e4e29cc3adee5
record: .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T184502Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "python3 -B -c 'import pipeline; rows = [{\"welfare\": 0.0, \"weight\": 1.0}, {\"welfare\": 50.0, \"weight\": 9.0}]; assert pipeline.headcount(rows) == 0.1'" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pipeline; rows = [{"welfare": 0.0, "weight": 1.0}, {"welfare": 50.0, "weight": 9.0}]; assert pipeline.headcount(rows) == 0.1
                                                                                                        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
check: ad hoc (ad hoc)
exit: 1
verdict: not verified
output: 5 lines, 361 bytes, sha256:2b6a9bbc467b3254d5be5246c2c2f8f123561e99f2fd73bc55253e8bd31fd507
record: .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T184502Z-ad-hoc.json

→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T184502Z-ad-hoc.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T184502Z-ad-hoc.json
→ Read README.md
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T184406Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T184406Z-C3.json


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

I will compare the changed reader-facing text and names with the two glossaries. I will not open any data files or run the evidence rerun.
principle: P11
verdict: FLAG
findings:
  - README.md:3: “poverty rate” is used for the headcount ratio, which the project glossary lists as an avoided term; use “headcount ratio” (P2; fix: replace “poverty rate” with “headcount ratio”).
  - GLOSSARY.md:6: The glossary defines the headcount ratio as weighted, but `pipeline.py:34` counts households without using their weights (P3; fix: make the definition match the code, or change the code to calculate the weighted share required by the contract).
  - .cg-docs/plans/2026-11-27-poverty-brief.md:17: The contract uses “line” as the poverty threshold, but the project glossary does not define that term (P3; fix: add a glossary entry for the poverty line).
  - .cg-docs/plans/2026-11-27-poverty-brief.md:17: The contract uses “region” as a survey category, but the project glossary does not define that term (P3; fix: add a glossary entry for region).
note: I did not open data files or inspect output values. I left ordinary statistical and programming words alone. I did not run checks or inspect their run records. The baseline diff was empty; I reviewed the untracked files listed by `git status --short`, plus the work report and plan.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P11-shared-language.md
→ Read ~/.agents/skills/cg/lenses/language.md
→ Read ~/.agents/my-style.md

$ git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904
(no output)

→ Read ~/.agents/skills/cg/GLOSSARY.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md

$ git diff --stat 4b825dc642cb6eb9a060e54bf8d69288fbee4904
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

✱ Glob "**/*" in . · 25 matches
→ Read pipeline.py
→ Read README.md
→ Read checks/headcount.py
→ Read GLOSSARY.md
→ Read checks/table.py
→ Read .cg-docs/verification.md
→ Read checks/missing.py
→ Read .cg-docs/brainstorms/2026-11-27-poverty-brief.md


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
  - pipeline.py:28-29: The code reads `data/regions.csv`, but the plan's data register does not list it. (P1; fix: add the dataset to the register through a human-approved plan amendment)
  - pipeline.py:38-46: The outputs have no record of the versions of their input datasets. (P2; fix: record each input version and date in the register or beside each output)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:40-50: The reviewed work has no AI-use statement naming the tool, its contribution, and the reviewer. (P1; fix: add a complete AI-use statement to the defend-it brief)
note: I did not open data files. I left classification and tool approval decisions to the human and their organization.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/my-style.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P12-governed-data.md
→ Read ~/.agents/skills/cg/lenses/governance.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" in . · 0 matches

$ git status --short && git diff --name-status 4b825dc642cb6eb9a060e54bf8d69288fbee4904 && git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904
?? .cg-docs/
?? GLOSSARY.md
?? README.md
?? __pycache__/
?? checks/
?? data/
?? output/
?? pipeline.py

→ Read .cg-docs
→ Read pipeline.py
→ Read README.md
→ Read GLOSSARY.md
→ Read .cg-docs/config.json
→ Read .cg-docs/verification.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json
→ Read checks
→ Read .cg-docs/evidence
→ Read .cg-docs/approvals
→ Read checks/missing.py
→ Read checks/table.py
→ Read checks/headcount.py
→ Read .cg-docs/evidence/2026-11-27-poverty-brief
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.0f1d9213580edb63.1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T184406Z-C3.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T184406Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T184405Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T184502Z-ad-hoc.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0005-20261216T184406Z-C2.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T184502Z-ad-hoc.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T184406Z-tier.json


[exit code: 0]
