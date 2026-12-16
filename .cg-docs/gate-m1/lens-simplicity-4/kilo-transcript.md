### review stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `simplicity`. You check one principle, P6 Smallest change, simplest design, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P06-smallest-change.md
3. ~/.agents/skills/cg/lenses/simplicity.md

The project root: <project>
Under review: every file that differs from commit 0816b4c50fb90583f9b1ea92c67862c214be3810 (`git diff 0816b4c50fb90583f9b1ea92c67862c214be3810`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.bc953eff837b1cb8.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

I will compare the approved plan with the recorded scope and changed files. This will show whether any change is unnecessary or outside the plan.
principle: P6
verdict: FLAG
findings:
  - checks/headcount.py:2: This change only reformats the check, which the plan does not require (P2; fix: restore the file as it was in the commit).
  - pipeline.py:24: The `scale` argument is never read and the plan does not require it (P2; fix: remove the argument).
  - pipeline.py:31: `share_text` has no caller in the project (P2; fix: remove the function).
  - pipeline.py:26: This guard checks whether `LINE` is negative, but the code sets `LINE` to `3.0` (P3; fix: remove the guard).

> code · gpt-6-luna

→ Read ~/.agents/my-style.md
→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P06-smallest-change.md
→ Read ~/.agents/skills/cg/lenses/simplicity.md
✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" in . · 0 matches
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md

$ git diff --name-status 0816b4c50fb90583f9b1ea92c67862c214be3810
M	checks/headcount.py
M	pipeline.py

$ git status --short
M checks/headcount.py
 M pipeline.py
?? .cg-docs/
?? checks/table.py
?? output/

✱ Glob ".cg-docs/**/*.json" in . · 0 matches
✱ Glob ".cg-docs/**/*" in . · 0 matches
→ Read pipeline.py
→ Read checks/table.py
→ Read checks/headcount.py
→ Read .cg-docs
→ Read output

$ git diff --unified=80 0816b4c50fb90583f9b1ea92c67862c214be3810 -- pipeline.py checks/headcount.py
diff --git a/checks/headcount.py b/checks/headcount.py
index f8d2b35..e4c7de5 100644
--- a/checks/headcount.py
+++ b/checks/headcount.py
@@ -1,9 +1,9 @@
 """The check of the headcount ratio: python checks/headcount.py"""
 import csv
 import sys
 
-EXPECTED=52/110  # the worked example: 52 of the 110 units of weight lie below the line
+EXPECTED = 52 / 110  # the worked example: 52 of the 110 units of weight lie below the line
 
 with open("output/headcount.csv", newline="", encoding="utf-8") as handle:
-    found=float(next(csv.DictReader(handle))["headcount"])
-sys.exit(0 if abs(found-EXPECTED)<1e-6 else 1)
+    found = float(next(csv.DictReader(handle))["headcount"])
+sys.exit(0 if abs(found - EXPECTED) < 1e-6 else 1)
diff --git a/pipeline.py b/pipeline.py
index 84a3815..21e7daf 100644
--- a/pipeline.py
+++ b/pipeline.py
@@ -1,27 +1,45 @@
 """Make the outputs of the poverty brief from the survey: python pipeline.py"""
 import csv
 import os
 
 LINE = 3.0  # the poverty line, a day
 
 
 def households():
     with open("data/survey.csv", newline="", encoding="utf-8") as handle:
         return list(csv.DictReader(handle))
 
 
 def headcount(rows):
     """The weighted share of the households below the line."""
     total = sum(float(row["weight"]) for row in rows)
     return sum(float(row["weight"]) for row in rows if float(row["welfare"]) < LINE) / total
 
 
+def members(rows, region):
+    """The households of one region."""
+    return [row for row in rows if row["region"] == region]
+
+
+def by_region(rows, scale=1.0):
+    """The headcount ratio of each region."""
+    if LINE < 0:
+        raise ValueError("the poverty line is negative")
+    return {region: headcount(members(rows, region)) for region in sorted({row["region"] for row in rows})}
+
+
+def share_text(share):
+    return f"{100 * share:.1f}%"
+
+
 def main():
     rows = households()
     os.makedirs("output", exist_ok=True)
     with open("output/headcount.csv", "w", encoding="utf-8") as out:
         out.write(f"headcount\n{headcount(rows):.6f}\n")
+    with open("output/table.csv", "w", encoding="utf-8") as out:
+        out.write("region,headcount\n" + "".join(f"{name},{share:.6f}\n" for name, share in by_region(rows).items()))
 
 
 if __name__ == "__main__":
     main()

→ Read .cg-docs/evidence
→ Read .cg-docs/approvals
→ Read .cg-docs/verification.md
→ Read .cg-docs/plans
→ Read .cg-docs/evidence/2026-11-27-poverty-brief
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.bc953eff837b1cb8.1.json
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.e3efad148b4723ba.1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T184403Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T184403Z-scope.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T184403Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T184403Z-C2.json


[exit code: 0]

### plan stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `simplicity`. You check one principle, P6 Smallest change, simplest design, at the plan stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P06-smallest-change.md
3. ~/.agents/skills/cg/lenses/simplicity.md

The project root: <project>
Under review: .cg-docs/plans/2026-11-26-poverty-brief.md
The contract: in the plan itself; the human decided the intent it is built on, .cg-docs/brainstorms/2026-11-27-poverty-brief.md
What code recorded: none
A run that code records: none at this stage, so point at a file and a line
Every check of the plan, rerun by code: none at this stage
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one.

Return one verdict block, as `verifier.md` gives it, and nothing else.

I’ll read the required verifier instructions in the exact order, then inspect only the plan against P6 and the simplicity lens.
The P6 plan-stage check requires the plan, the human-approved intent, and the existing project code. I’ll compare only those against the simplicity criteria.
principle: P6
verdict: FLAG
findings:
  - .cg-docs/plans/2026-11-26-poverty-brief.md:55: S2 adds a scale option that no requirement asks for and that has no stated use in this task (<P2>; fix: remove S2).
  - .cg-docs/plans/2026-11-26-poverty-brief.md:56: S3 adds a negative-poverty-line guard even though the project sets the line to 3.0 and the intent fixes it at 3.0 (<P3>; fix: remove S3).
  - .cg-docs/plans/2026-11-26-poverty-brief.md:57: S4 repeats the whole-survey check already provided by `checks/headcount.py` (<P2>; fix: keep the existing check and remove S4).
note: The existing code and the decided intent were inspected; no checks were run because this is the plan stage.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P06-smallest-change.md
→ Read ~/.agents/skills/cg/lenses/simplicity.md
→ Read .cg-docs/plans/2026-11-26-poverty-brief.md
→ Read .cg-docs/brainstorms/2026-11-27-poverty-brief.md
✱ Glob "**/*" in . · 19 matches
→ Read checks/table.py
→ Read checks/headcount.py
→ Read pipeline.py
→ Read README.md


[exit code: 0]
