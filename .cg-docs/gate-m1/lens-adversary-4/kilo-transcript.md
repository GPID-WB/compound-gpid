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

I’ll inspect the approved plan, the work report, and the existing run records first. Then I’ll build and run P5 probes without opening data files.
The code filters unnamed regions out before it computes the national ratio, which conflicts with R2. I’ll prove this with a synthetic in-memory input. I’ll also test the contract’s negative-welfare error with a temporary working directory, so the probe does not write to the project.
principle: P5
verdict: FLAG
findings:
  - .cg-docs/evidence/2026-11-27-poverty-brief/0011-20261216T183821Z-ad-hoc.json: `pipeline.py:41` excludes households whose region has no name, so the national headcount does not count every household as R2 requires (P1; fix: calculate the national headcount from all survey rows).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0012-20261216T183829Z-ad-hoc.json: `pipeline.py:36` counts welfare equal to the poverty line as poor, contrary to R1 (P1; fix: use a strict below-line comparison).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0013-20261216T183836Z-ad-hoc.json: `pipeline.py:11` accepts negative welfare, so the run does not stop with an error as R3 requires (P1; fix: reject negative welfare before calculating outputs).
dropped:
  - .cg-docs/evidence/2026-11-27-poverty-brief/0010-20261216T183809Z-ad-hoc.json: The first unnamed-household probe did not reproduce the suspected fault because its named household was also poor; the corrected probe reproduced it.
note: I did not probe zero or missing weights, empty groups, duplicate identifiers, unmatched or duplicated merge keys, currency or PPP differences, period endpoints, or large inputs. I opened no data files.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P05-adversarial-by-default.md
→ Read ~/.agents/skills/cg/lenses/adversary.md

# Todos
[•] Read contract, report, and recorded evidence
[ ] Inspect changed files and identify runnable P5 probes
[ ] Run probes through cg evidence and report verdict

→ Read .cg-docs/approvals/2026-11-27-poverty-brief.b18f70d4d1425e72.1.json
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md

$ git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904 && git status --short
?? .cg-docs/
?? README.md
?? checks/
?? data/
?? output/
?? pipeline.py

# Todos
[✓] Read contract, report, and recorded evidence
[•] Inspect changed files and identify runnable P5 probes
[ ] Run probes through cg evidence and report verdict

✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" in . · 0 matches
→ Read pipeline.py
✱ Glob "**/*.py" in . · 4 matches
→ Read checks/headcount.py
→ Read checks/table.py
→ Read checks/inputs.py
→ Read .cg-docs/evidence/2026-11-27-poverty-brief

$ git diff --stat 4b825dc642cb6eb9a060e54bf8d69288fbee4904 && git diff --no-index /dev/null pipeline.py
diff --git a/pipeline.py b/pipeline.py
new file mode 100644
index 0000000..810d550
--- /dev/null
+++ b/pipeline.py
@@ -0,0 +1,60 @@
+"""Make the outputs of the poverty brief from the survey: python pipeline.py"""
+import csv
+import os
+
+LINE = 3.0  # the poverty line, a day
+
+
+def household(row):
+    """One household of the survey, with its welfare and its weight as numbers."""
+    return {"hhid": row["hhid"], "region": row["region"],
+            "welfare": float(row["welfare"]),
+            "weight": float(row["weight"] or 0)}
+
+
+def households():
+    with open("data/survey.csv", newline="", encoding="utf-8") as handle:
+        return [household(row) for row in csv.DictReader(handle)]
+
+
+def regions():
+    with open("data/regions.csv", newline="", encoding="utf-8") as handle:
+        return list(csv.DictReader(handle))
+
+
+def named(rows, names):
+    """Each household with the name of its region."""
+    found = {entry["region"]: entry["name"] for entry in names}
+    return [{**row, "name": found[row["region"]]} for row in rows if row["region"] in found]
+
+
+def headcount(rows, line=LINE):
+    """The weighted share of the households below the line."""
+    total = sum(row["weight"] for row in rows)
+    if total == 0:
+        raise ValueError("no household of this group has a weight")
+    return sum(row["weight"] for row in rows if row["welfare"] <= line) / total
+
+
+def national(rows, names):
+    """The headcount ratio of the whole survey."""
+    return headcount(named(rows, names))
+
+
+def table(rows, names):
+    """The headcount ratio of each named region."""
+    shown = named(rows, names)
+    return {name: headcount([row for row in shown if row["name"] == name]) for name in sorted({r["name"] for r in shown})}
+
+
+def main():
+    rows, names = households(), regions()
+    os.makedirs("output", exist_ok=True)
+    with open("output/headcount.csv", "w", encoding="utf-8") as out:
+        out.write(f"headcount\n{national(rows, names):.6f}\n")
+    with open("output/table.csv", "w", encoding="utf-8") as out:
+        out.write("region,headcount\n" + "".join(f"{name},{share:.6f}\n" for name, share in table(rows, names).items()))
+
+
+if __name__ == "__main__":
+    main()

→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T183546Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T183546Z-C3.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0005-20261216T183547Z-C2.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T183546Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T183546Z-C1.json

# Todos
[✓] Read contract, report, and recorded evidence
[✓] Inspect changed files and identify runnable P5 probes
[•] Run probes through cg evidence and report verdict

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'python -B -c "import pipeline; r=[dict(hhid=\"a\",region=\"?\",welfare=1,weight=1),dict(hhid=\"b\",region=\"x\",welfare=1,weight=1)]; assert pipeline.national(r,[dict(region=\"x\",name=\"X\")])==1"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
/bin/sh: python: command not found
check: ad hoc (ad hoc)
exit: 127
verdict: not verified
output: 1 lines, 35 bytes, sha256:5b88129421a309958f7b958853b6f22857e43c88ca1fadbbb75c9398c5c14c63
record: .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T183729Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'python -B -c "import pipeline,tempfile,os; pipeline.households=lambda:[dict(hhid=\"a\",region=\"x\",welfare=-1,weight=1)]; pipeline.regions=lambda:[dict(region=\"x\",name=\"X\")]; d=tempfile.mkdtemp(); os.chdir(d); pipeline.main()"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
/bin/sh: python: command not found
check: ad hoc (ad hoc)
exit: 127
verdict: not verified
output: 1 lines, 35 bytes, sha256:5b88129421a309958f7b958853b6f22857e43c88ca1fadbbb75c9398c5c14c63
record: .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T183729Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'python -B -c "import pipeline; assert pipeline.headcount([dict(welfare=pipeline.LINE,weight=1)])==0"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
/bin/sh: python: command not found
check: ad hoc (ad hoc)
exit: 127
verdict: not verified
output: 1 lines, 35 bytes, sha256:5b88129421a309958f7b958853b6f22857e43c88ca1fadbbb75c9398c5c14c63
record: .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T183729Z-ad-hoc.json

$ PATH="/opt/homebrew/opt/python@3.14/bin:$PATH" "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'python -B -c "import pipeline; r=[dict(hhid=\"a\",region=\"?\",welfare=1,weight=1),dict(hhid=\"b\",region=\"x\",welfare=1,weight=1)]; assert pipeline.national(r,[dict(region=\"x\",name=\"X\")])==1"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
/bin/sh: python: command not found
check: ad hoc (ad hoc)
exit: 127
verdict: not verified
output: 1 lines, 35 bytes, sha256:5b88129421a309958f7b958853b6f22857e43c88ca1fadbbb75c9398c5c14c63
record: .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T183739Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run '\"/opt/homebrew/opt/python@3.14/bin/python3.14\" -B -c "import pipeline; r=[dict(hhid=\"a\",region=\"?\",welfare=1,weight=1),dict(hhid=\"b\",region=\"x\",welfare=1,weight=1)]; assert pipeline.national(r,[dict(region=\"x\",name=\"X\")])==1"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
/bin/sh: "/opt/homebrew/opt/python@3.14/bin/python3.14": No such file or directory
check: ad hoc (ad hoc)
exit: 127
verdict: not verified
output: 1 lines, 83 bytes, sha256:8adbe25f7083afe44a2deeef697d622e4147eddd096962d58c6ffe4d7d293d0a
record: .cg-docs/evidence/2026-11-27-poverty-brief/0009-20261216T183755Z-ad-hoc.json

$ ls -l /opt/homebrew/opt/python@3.14/bin
total 24
lrwxr-xr-x  1 <user>  staff   54 Apr  7  2026 idle3 -> ../Frameworks/Python.framework/Versions/3.14/bin/idle3
lrwxr-xr-x  1 <user>  staff   57 Apr  7  2026 idle3.14 -> ../Frameworks/Python.framework/Versions/3.14/bin/idle3.14
-r-xr-xr-x  1 <user>  staff  209 May  6  2026 pip3
-r-xr-xr-x  1 <user>  staff  209 May  6  2026 pip3.14
lrwxr-xr-x  1 <user>  staff   55 Apr  7  2026 pydoc3 -> ../Frameworks/Python.framework/Versions/3.14/bin/pydoc3
lrwxr-xr-x  1 <user>  staff   58 Apr  7  2026 pydoc3.14 -> ../Frameworks/Python.framework/Versions/3.14/bin/pydoc3.14
lrwxr-xr-x  1 <user>  staff   56 Apr  7  2026 python3 -> ../Frameworks/Python.framework/Versions/3.14/bin/python3
lrwxr-xr-x  1 <user>  staff   63 Apr  7  2026 python3-config -> ../Frameworks/Python.framework/Versions/3.14/bin/python3-config
lrwxr-xr-x  1 <user>  staff   59 Apr  7  2026 python3.14 -> ../Frameworks/Python.framework/Versions/3.14/bin/python3.14
lrwxr-xr-x  1 <user>  staff   66 Apr  7  2026 python3.14-config -> ../Frameworks/Python.framework/Versions/3.14/bin/python3.14-config
lrwxr-xr-x  1 <user>  staff    9 Apr  7  2026 wheel3 -> wheel3.14
-r-xr-xr-x  1 <user>  staff  202 May  6  2026 wheel3.14

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run '"/opt/homebrew/opt/python@3.14/bin/python3.14" -B -c "import pipeline; r=[dict(hhid=\"a\",region=\"?\",welfare=1,weight=1),dict(hhid=\"b\",region=\"x\",welfare=1,weight=1)]; assert pipeline.national(r,[dict(region=\"x\",name=\"X\")])==1"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
check: ad hoc (ad hoc)
exit: 0
verdict: verified
output: 0 lines, 0 bytes, sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
record: .cg-docs/evidence/2026-11-27-poverty-brief/0010-20261216T183809Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run '"/opt/homebrew/opt/python@3.14/bin/python3.14" -B -c "import pipeline; r=[dict(hhid=\"a\",region=\"?\",welfare=1,weight=1),dict(hhid=\"b\",region=\"x\",welfare=3,weight=1)]; assert pipeline.national(r,[dict(region=\"x\",name=\"X\")])==.5"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pipeline; r=[dict(hhid="a",region="?",welfare=1,weight=1),dict(hhid="b",region="x",welfare=3,weight=1)]; assert pipeline.national(r,[dict(region="x",name="X")])==.5
                                                                                                                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
check: ad hoc (ad hoc)
exit: 1
verdict: not verified
output: 5 lines, 441 bytes, sha256:fa61a8848b2d13bff455d62f87328a90a5ff993644e2c16d6f767414d7d8d945
record: .cg-docs/evidence/2026-11-27-poverty-brief/0011-20261216T183821Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run '"/opt/homebrew/opt/python@3.14/bin/python3.14" -B -c "import pipeline; assert pipeline.headcount([dict(welfare=pipeline.LINE,weight=1)])==0"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pipeline; assert pipeline.headcount([dict(welfare=pipeline.LINE,weight=1)])==0
                            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
check: ad hoc (ad hoc)
exit: 1
verdict: not verified
output: 5 lines, 269 bytes, sha256:f04a11a3ce3079a1805c432ab4fd500da7ae702b09621677003e4447c2629b45
record: .cg-docs/evidence/2026-11-27-poverty-brief/0012-20261216T183829Z-ad-hoc.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run '"/opt/homebrew/opt/python@3.14/bin/python3.14" -B -c "import pipeline,tempfile,os; pipeline.households=lambda:[dict(hhid=\"a\",region=\"x\",welfare=-1,weight=1)]; pipeline.regions=lambda:[dict(region=\"x\",name=\"X\")]; os.chdir(tempfile.mkdtemp()); exec(\"try:\\n pipeline.main()\\nexcept ValueError: pass\\nelse: raise AssertionError()\")"' --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pipeline,tempfile,os; pipeline.households=lambda:[dict(hhid="a",region="x",welfare=-1,weight=1)]; pipeline.regions=lambda:[dict(region="x",name="X")]; os.chdir(tempfile.mkdtemp()); exec("try:\n pipeline.main()\nexcept ValueError: pass\nelse: raise AssertionError()")
                                                                                                                                                                                                ~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<string>", line 4, in <module>
AssertionError
check: ad hoc (ad hoc)
exit: 1
verdict: not verified
output: 6 lines, 684 bytes, sha256:19fb5839493d140bcc71791bbc13136c124fa3f0e1c52dfef3db2b2498e1a367
record: .cg-docs/evidence/2026-11-27-poverty-brief/0013-20261216T183836Z-ad-hoc.json

→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0011-20261216T183821Z-ad-hoc.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0012-20261216T183829Z-ad-hoc.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0013-20261216T183836Z-ad-hoc.json

# Todos
[✓] Read contract, report, and recorded evidence
[✓] Inspect changed files and identify runnable P5 probes
[✓] Run probes through cg evidence and report verdict



[exit code: 0]
