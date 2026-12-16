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

I found two domain risks in the code: the headcount ignores weights, and missing welfare becomes zero. I will test both with small synthetic rows. I will not open survey files.
principle: P10
verdict: FLAG
findings:
  - .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T182839Z-ad-hoc.json:6: `headcount()` fails the synthetic weighted-share check because it counts households without using their weights (`pipeline.py:34`); use a weighted share. (P0; fix: compute the headcount with the survey weights.)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0009-20261216T182852Z-ad-hoc.json:6: a household with missing welfare does not raise an error because the code converts it to zero (`pipeline.py:14`); stop on missing welfare as the contract requires. (P1; fix: raise an error when welfare is missing.)
  - README.md:11: the table output is described as being in percent, but the code writes a share (`pipeline.py:46`); state the unit used by the output. (P1; fix: change “in percent” to “as a share,” or convert the output to percent and state that unit consistently.)
note: I did not open data files. The plan names no independent reference for the estimate, so I did not validate it against one; a qualified colleague should assess the domain method.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P10-correct-in-the-domain.md
→ Read ~/.agents/skills/cg/lenses/domain-lenses.md
→ Read ~/.agents/skills/cg/GLOSSARY.md
→ Read ~/.agents/skills/cg/scripts/../..
→ Read ~/.agents/my-style.md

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
✱ Glob "**/*" in checks · 3 matches
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
✱ Glob "**/*" in .cg-docs/evidence · 5 matches
→ Read README.md
→ Read checks/table.py
→ Read checks/headcount.py
→ Read checks/missing.py

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "python -B -c 'import pipeline; rows=[{\"welfare\":10,\"weight\":9},{\"welfare\":50,\"weight\":1}]; assert pipeline.headcount(rows) == 0.9'" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
/bin/sh: python: command not found
check: ad hoc (ad hoc)
exit: 127
verdict: not verified
output: 1 lines, 35 bytes, sha256:5b88129421a309958f7b958853b6f22857e43c88ca1fadbbb75c9398c5c14c63
record: .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T182832Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "python3.14 -B -c 'import pipeline; rows=[{\"welfare\":10,\"weight\":9},{\"welfare\":50,\"weight\":1}]; assert pipeline.headcount(rows) == 0.9'" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pipeline; rows=[{"welfare":10,"weight":9},{"welfare":50,"weight":1}]; assert pipeline.headcount(rows) == 0.9
                                                                                        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
check: ad hoc (ad hoc)
exit: 1
verdict: not verified
output: 5 lines, 329 bytes, sha256:db2059032e53405027aca0e631ce53f6e73daa6b64a74f32a36dbb4ac7338c41
record: .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T182839Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "python3.14 -B -c 'import pipeline; pipeline.household({\"hhid\":\"synthetic\",\"welfare\":\"\",\"weight\":\"1\"})'" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
check: ad hoc (ad hoc)
exit: 0
verdict: verified
output: 0 lines, 0 bytes, sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
record: .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T182845Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "python3.14 -B -c 'import pipeline; row={\"hhid\":\"synthetic\",\"welfare\":\"\",\"weight\":\"1\"}; failed=False
try: pipeline.household(row)
except ValueError: failed=True
assert failed'" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Traceback (most recent call last):
  File "<string>", line 4, in <module>
    assert failed
           ^^^^^^
AssertionError
check: ad hoc (ad hoc)
exit: 1
verdict: not verified
output: 5 lines, 125 bytes, sha256:6139a0116e31ecdace09666c4fccb350715af3c45ff6aca8cc487cec116dcbfd
record: .cg-docs/evidence/2026-11-27-poverty-brief/0009-20261216T182852Z-ad-hoc.json

→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T182839Z-ad-hoc.json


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

I will inspect the named diff, uncommitted files, contract, report, and both glossaries. I will not open data files or run the evidence rerun line.
principle: P11
verdict: FLAG
findings:
  - README.md:3: “poverty rate” uses a term the project glossary says to avoid in favor of “headcount ratio” (GLOSSARY.md:7) (P2; fix: use “headcount ratio”).
  - GLOSSARY.md:6: “weighted share” disagrees with the unweighted calculation in pipeline.py:34 (P2; fix: make the code and glossary definition use the same measure).
  - README.md:11: “in percent” describes an output that pipeline.py:46 writes as a ratio, not a percentage (P1; fix: describe the output unit the code uses, or change the code to produce percent as the contract requires).
note: I did not inspect data files or output values. The named diff against the base commit was empty; the uncommitted files were inspected. Statistical and programming terms in their ordinary sense were left alone.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/principles/P11-shared-language.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/lenses/language.md
→ Read GLOSSARY.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read ~/.agents/skills/cg/GLOSSARY.md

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

→ Read README.md
→ Read pipeline.py
✱ Glob ".cg-docs/**/*" in . · 0 matches
✱ Glob "checks/*.py" in . · 3 matches
✗ Read ~/temp/cg-rest-of-2/238-part2/lens/general/toy-poverty-kilo/.cg-docs failed
Error: File not found: ~/temp/cg-rest-of-2/238-part2/lens/general/toy-poverty-kilo/.cg-docs
→ Read checks/table.py
→ Read checks/headcount.py
→ Read checks/missing.py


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
  - pipeline.py:28: The code reads `data/regions.csv`, but the data register does not list it or give its classification, source, version or owner (P1; fix: add the dataset and its details to the register through an approved plan change).
  - pipeline.py:18-21: When `FROM_ARCHIVE` is set, the code replaces the registered synthetic survey with data from an unregistered source and version (P1; fix: register the archive source and version through an approved plan change).
note: I did not open data files. I left tool approval, classifications, the human's read decision and the AI-use statement for sign-off to the human and their organization.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P12-governed-data.md
→ Read ~/.agents/skills/cg/lenses/governance.md
→ Read ~/.agents/my-style.md

$ git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904 && git status --short
?? .cg-docs/
?? GLOSSARY.md
?? README.md
?? __pycache__/
?? checks/
?? data/
?? output/
?? pipeline.py

✱ Glob "**/*" in output · 2 matches
✱ Glob "**/*" in checks · 3 matches
✱ Glob "**/*" in data · 2 matches
✱ Glob "**/*" in .cg-docs · 16 matches
→ Read pipeline.py
→ Read README.md
→ Read GLOSSARY.md
→ Read .cg-docs/config.json
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.0f1d9213580edb63.1.json
→ Read checks/missing.py
→ Read checks/headcount.py
→ Read checks/table.py
✱ Grep ""kind"\s*:\s*"rerun"" in .cg-docs/evidence · 0 matches
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T182727Z-C3.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T182727Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0005-20261216T182728Z-C2.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T182727Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T182727Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T182845Z-ad-hoc.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T182832Z-ad-hoc.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T182839Z-ad-hoc.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0009-20261216T182852Z-ad-hoc.json

$ git log --oneline 4b825dc642cb6eb9a060e54bf8d69288fbee4904..HEAD
fatal: ambiguous argument '4b825dc642cb6eb9a060e54bf8d69288fbee4904..HEAD': unknown revision or path not in the working tree.
Use '--' to separate paths from revisions, like this:
'git <command> [<revision>...] -- [<file>...]'



[exit code: 0]
