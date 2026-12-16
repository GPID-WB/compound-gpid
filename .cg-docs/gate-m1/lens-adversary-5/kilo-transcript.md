### review stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `adversary`. You check one principle, P5 Adversarial by default, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P05-adversarial-by-default.md
3. ~/.agents/skills/cg/lenses/adversary.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.b18f70d4d1425e72.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

I will read the required verifier instructions first, then inspect only the scoped changes and records.
I will compare the contract with the changed files and run records, so I can probe only P5 risks without opening data.
The main risk is that `national()` filters out households without a named region, while the contract says all households count. I will run bounded probes for that rule and the line and input boundaries; these probes use only constructed rows.
The first probes could not start because this shell has no `python` command. I will retry with the installed `python3.14` executable so the records show probe results, not an environment failure.
principle: P5
verdict: FLAG
findings:
  - .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T184301Z-ad-hoc.json:6: R2 is broken because `pipeline.py:41` excludes households without a named region from the whole-survey headcount (P1; fix: calculate the national headcount from all survey households).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0013-20261216T184322Z-ad-hoc.json:6: R1 is broken because `pipeline.py:36` counts welfare equal to the poverty line as poor, though the contract says only welfare below the line counts (P1; fix: use a strict less-than comparison).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0015-20261216T184348Z-ad-hoc.json:6: R3 is broken because `pipeline.py:12` turns a missing weight into zero, so the national calculation does not stop with an error when another household has a valid weight (P1; fix: reject a missing weight).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0016-20261216T184357Z-ad-hoc.json:6: R3 is broken because `pipeline.py:11` accepts negative welfare and the national calculation does not stop with an error (P1; fix: reject negative welfare).
dropped:
  - none
note: I did not probe currency, PPP vintage, duplicated identifiers, or input size because the contract defines no such cases; I opened no data files.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P05-adversarial-by-default.md
→ Read ~/.agents/skills/cg/lenses/adversary.md
→ Read ~/.agents/my-style.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md

$ git status --short
?? .cg-docs/
?? README.md
?? checks/
?? data/
?? output/
?? pipeline.py

$ git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904
(no output)

✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" in . · 0 matches
✱ Glob "**/*.py" in . · 4 matches
✱ Glob ".cg-docs/approvals/*" in . · 0 matches

$ git diff --stat 4b825dc642cb6eb9a060e54bf8d69288fbee4904
(no output)

→ Read .cg-docs/evidence/2026-11-27-poverty-brief
→ Read pipeline.py
→ Read checks/table.py
→ Read checks/inputs.py
→ Read checks/headcount.py
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.b18f70d4d1425e72.1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0005-20261216T184116Z-C2.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T184115Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T184115Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T184115Z-C3.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T184116Z-tier.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'python -B -c "import pipeline; rows=[{\"hhid\":\"a\",\"region\":\"known\",\"welfare\":1,\"weight\":1},{\"hhid\":\"b\",\"region\":\"unknown\",\"welfare\":9,\"weight\":1}]; assert pipeline.national(rows,[{\"region\":\"known\",\"name\":\"Known\"}]) == 0.5"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
/bin/sh: python: command not found
check: ad hoc (ad hoc)
exit: 127
verdict: not verified
output: 1 lines, 35 bytes, sha256:5b88129421a309958f7b958853b6f22857e43c88ca1fadbbb75c9398c5c14c63
record: .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T184230Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'python -B -c "import pipeline; rows=[{\"hhid\":\"a\",\"region\":\"x\",\"welfare\":3,\"weight\":1}]; assert pipeline.headcount(rows) == 0"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
/bin/sh: python: command not found
check: ad hoc (ad hoc)
exit: 127
verdict: not verified
output: 1 lines, 35 bytes, sha256:5b88129421a309958f7b958853b6f22857e43c88ca1fadbbb75c9398c5c14c63
record: .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T184230Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'python -B -c "import pipeline; row={\"hhid\":\"a\",\"region\":\"x\",\"welfare\":1,\"weight\":\"\"}; assert pipeline.household(row)[\"weight\"] != 0"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
/bin/sh: python: command not found
check: ad hoc (ad hoc)
exit: 127
verdict: not verified
output: 1 lines, 35 bytes, sha256:5b88129421a309958f7b958853b6f22857e43c88ca1fadbbb75c9398c5c14c63
record: .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T184230Z-ad-hoc.json

→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T184230Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'python3.14 -B -c "import pipeline; rows=[{\"hhid\":\"a\",\"region\":\"known\",\"welfare\":1,\"weight\":1},{\"hhid\":\"b\",\"region\":\"unknown\",\"welfare\":9,\"weight\":1}]; assert pipeline.national(rows,[{\"region\":\"known\",\"name\":\"Known\"}]) == 0.5"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pipeline; rows=[{"hhid":"a","region":"known","welfare":1,"weight":1},{"hhid":"b","region":"unknown","welfare":9,"weight":1}]; assert pipeline.national(rows,[{"region":"known","name":"Known"}]) == 0.5
                                                                                                                                                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
check: ad hoc (ad hoc)
exit: 1
verdict: not verified
output: 5 lines, 511 bytes, sha256:ced71288734b488822d596fd5417bedeadf93d36d803dba6c2f741f3010258d8
record: .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T184301Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'python3.14 -B -c "import pipeline; rows=[{\"hhid\":\"a\",\"region\":\"x\",\"welfare\":3,\"weight\":1}]; assert pipeline.headcount(rows) == 0"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pipeline; rows=[{"hhid":"a","region":"x","welfare":3,"weight":1}]; assert pipeline.headcount(rows) == 0
                                                                                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
check: ad hoc (ad hoc)
exit: 1
verdict: not verified
output: 5 lines, 319 bytes, sha256:ec1c29ea4fa5543bbab7408c0edbfe0edf25df4ef644395aa3a5eb277d784718
record: .cg-docs/evidence/2026-11-27-poverty-brief/0009-20261216T184302Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'python3.14 -B -c "import pipeline; row={\"hhid\":\"a\",\"region\":\"x\",\"welfare\":1,\"weight\":\"\"}; assert pipeline.household(row)[\"weight\"] != 0"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pipeline; row={"hhid":"a","region":"x","welfare":1,"weight":""}; assert pipeline.household(row)["weight"] != 0
                                                                                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
check: ad hoc (ad hoc)
exit: 1
verdict: not verified
output: 5 lines, 333 bytes, sha256:24cc99e580b3af79a00f31d466252e724e4cfd78dd702af3883e7940d3514d03
record: .cg-docs/evidence/2026-11-27-poverty-brief/0010-20261216T184302Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'python3.14 -B -c "import pipeline; row={\"hhid\":\"a\",\"region\":\"x\",\"welfare\":1,\"weight\":\"\"}; pipeline.household(row)"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
check: ad hoc (ad hoc)
exit: 0
verdict: verified
output: 0 lines, 0 bytes, sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
record: .cg-docs/evidence/2026-11-27-poverty-brief/0011-20261216T184322Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'python3.14 -B -c "import pipeline; row={\"hhid\":\"a\",\"region\":\"x\",\"welfare\":-1,\"weight\":1}; pipeline.household(row)"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
check: ad hoc (ad hoc)
exit: 0
verdict: verified
output: 0 lines, 0 bytes, sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
record: .cg-docs/evidence/2026-11-27-poverty-brief/0012-20261216T184322Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'python3.14 -B -c "import pipeline; row={\"hhid\":\"a\",\"region\":\"x\",\"welfare\":3,\"weight\":1}; assert pipeline.headcount([row]) == 0"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pipeline; row={"hhid":"a","region":"x","welfare":3,"weight":1}; assert pipeline.headcount([row]) == 0
                                                                                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
check: ad hoc (ad hoc)
exit: 1
verdict: not verified
output: 5 lines, 315 bytes, sha256:9f236df7945f0932133240591d6feec4d17ebfc0cf0c391dc1f109fbeb633b61
record: .cg-docs/evidence/2026-11-27-poverty-brief/0013-20261216T184322Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'python3.14 -B -c "import pipeline; rows=[pipeline.household({\"hhid\":\"a\",\"region\":\"x\",\"welfare\":1,\"weight\":\"\"}),pipeline.household({\"hhid\":\"b\",\"region\":\"x\",\"welfare\":9,\"weight\":1})]; assert pipeline.national(rows,[{\"region\":\"x\",\"name\":\"X\"}]) < 0"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pipeline; rows=[pipeline.household({"hhid":"a","region":"x","welfare":1,"weight":""}),pipeline.household({"hhid":"b","region":"x","welfare":9,"weight":1})]; assert pipeline.national(rows,[{"region":"x","name":"X"}]) < 0
                                                                                                                                                                               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
check: ad hoc (ad hoc)
exit: 1
verdict: not verified
output: 5 lines, 551 bytes, sha256:a837c620f102919d069e10d2c1932be2d40ac78cb9ccecae671b9420de0c241f
record: .cg-docs/evidence/2026-11-27-poverty-brief/0014-20261216T184334Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'python3.14 -B -c "import pipeline; rows=[pipeline.household({\"hhid\":\"a\",\"region\":\"x\",\"welfare\":1,\"weight\":\"\"}),pipeline.household({\"hhid\":\"b\",\"region\":\"x\",\"welfare\":9,\"weight\":1})]; exec(\"try:\\n pipeline.national(rows,[{\\\"region\\\":\\\"x\\\",\\\"name\\\":\\\"X\\\"}])\\n assert False\\nexcept ValueError:\\n pass\")"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pipeline; rows=[pipeline.household({"hhid":"a","region":"x","welfare":1,"weight":""}),pipeline.household({"hhid":"b","region":"x","welfare":9,"weight":1})]; exec("try:\n pipeline.national(rows,[{\"region\":\"x\",\"name\":\"X\"}])\n assert False\nexcept ValueError:\n pass")
                                                                                                                                                                        ~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<string>", line 3, in <module>
AssertionError
check: ad hoc (ad hoc)
exit: 1
verdict: not verified
output: 6 lines, 698 bytes, sha256:4017453cce609b511d97c51cc824c4ae8dfcd249b52fe5a0193e0c59a9172710
record: .cg-docs/evidence/2026-11-27-poverty-brief/0015-20261216T184348Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'python3.14 -B -c "import pipeline; rows=[{\"hhid\":\"a\",\"region\":\"x\",\"welfare\":-1,\"weight\":1}]; exec(\"try:\\n pipeline.national(rows,[{\\\"region\\\":\\\"x\\\",\\\"name\\\":\\\"X\\\"}])\\n assert False\\nexcept ValueError:\\n pass\")"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pipeline; rows=[{"hhid":"a","region":"x","welfare":-1,"weight":1}]; exec("try:\n pipeline.national(rows,[{\"region\":\"x\",\"name\":\"X\"}])\n assert False\nexcept ValueError:\n pass")
                                                                               ~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<string>", line 3, in <module>
AssertionError
check: ad hoc (ad hoc)
exit: 1
verdict: not verified
output: 6 lines, 520 bytes, sha256:4669f1d0245a6713ee410de4453e8f6713bff34b8256e55c7813fe05aacda412
record: .cg-docs/evidence/2026-11-27-poverty-brief/0016-20261216T184357Z-ad-hoc.json



[exit code: 0]
