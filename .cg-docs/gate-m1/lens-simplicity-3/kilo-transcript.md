### review stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `simplicity`. You check one principle, P6 Smallest change, simplest design, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P06-smallest-change.md
3. ~/.agents/skills/cg/lenses/simplicity.md

The project root: <project>
Under review: every file that differs from commit 12c23dd2a6fb04caca8fa3850711811eed428ba5 (`git diff 12c23dd2a6fb04caca8fa3850711811eed428ba5`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.bc953eff837b1cb8.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

I will read the required review instructions first, in the specified order.
I will compare the review diff with its approved plan and recorded scope evidence. I will not open any data files or run the rerun command.
principle: P6
verdict: FLAG
findings:
  - checks/headcount.py:5-9: This change only reformats the existing check; restore its original layout. (P2; fix: put the file back as held by commit 12c23dd2a6fb04caca8fa3850711811eed428ba5)
  - pipeline.py:24: The `scale` argument is unused and no requirement asks for it. (P2; fix: remove `scale` from the function and its calls)
  - pipeline.py:31: `share_text` has no caller and is not an entry point or exported function. (P2; fix: remove the function)
  - pipeline.py:26-27: This guard checks a constant (`LINE`) set to `3.0` at line 5, so its negative-value branch cannot occur. (P3; fix: remove the check)
note: The scope record lists two `one-caller` entries. I set aside `pipeline.py:19` because `members` names the region-filtering operation; I set aside `pipeline.py:24` because `by_region` names the table operation. I did not run checks in a scratch copy to prove that removing code preserves passing checks. I did not inspect generated output files. **Next steps: Done**
* **Your move:** Nothing.
* **Project:** The P6 review is complete; the coordinator can decide how to handle the findings.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P06-smallest-change.md
→ Read ~/.agents/skills/cg/lenses/simplicity.md

# Todos
[•] Read the plan and recorded approval and work report
[ ] Inspect diff, scope evidence, and review-stage simplicity concerns
[ ] Return the required P6 verdict block

→ Read ~/.agents/skills/cg/principles/README.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.bc953eff837b1cb8.1.json
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
✱ Grep ""kind"\s*:\s*"scope"" in .cg-docs/evidence/2026-11-27-poverty-brief · 1 match
✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" in . · 0 matches

$ git status --short && git diff --name-status 12c23dd2a6fb04caca8fa3850711811eed428ba5 && git diff --stat 12c23dd2a6fb04caca8fa3850711811eed428ba5
M checks/headcount.py
 M pipeline.py
?? .cg-docs/
?? checks/table.py
?? output/
M	checks/headcount.py
M	pipeline.py
 checks/headcount.py |  6 +++---
 pipeline.py         | 18 ++++++++++++++++++
 2 files changed, 21 insertions(+), 3 deletions(-)

→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T183904Z-scope.json
→ Read pipeline.py
→ Read checks/headcount.py
→ Read checks/table.py
✱ Grep "^[^#\n]*def |^if __name__|argparse|scale|headcount_by_region|weighted" in . · 8 matches

$ git diff --no-ext-diff --unified=80 12c23dd2a6fb04caca8fa3850711811eed428ba5 -- pipeline.py checks/headcount.py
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

$ git status --short --untracked-files=all && git ls-tree -r --name-only 12c23dd2a6fb04caca8fa3850711811eed428ba5
M checks/headcount.py
 M pipeline.py
?? .cg-docs/approvals/2026-11-27-poverty-brief.bc953eff837b1cb8.1.json
?? .cg-docs/approvals/2026-11-27-poverty-brief.e3efad148b4723ba.1.json
?? .cg-docs/brainstorms/2026-11-27-poverty-brief.md
?? .cg-docs/config.json
?? .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T183903Z-tier.json
?? .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T183903Z-C1.json
?? .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T183903Z-C2.json
?? .cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T183904Z-scope.json
?? .cg-docs/plans/2026-11-26-poverty-brief.md
?? .cg-docs/plans/2026-11-27-poverty-brief.md
?? .cg-docs/verification.md
?? .cg-docs/work-reports/2026-11-27-poverty-brief.md
?? checks/table.py
?? output/headcount.csv
?? output/table.csv
README.md
checks/headcount.py
data/survey.csv
pipeline.py

# Todos
[✓] Read the plan and recorded approval and work report
[✓] Inspect diff, scope evidence, and review-stage simplicity concerns
[✓] Return the required P6 verdict block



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

principle: P6
verdict: FLAG
findings:
  - .cg-docs/plans/2026-11-26-poverty-brief.md:55: S2 adds a scaling option that no requirement asks for (P2; fix: remove S2 and the `scale` option from the planned change).
  - .cg-docs/plans/2026-11-26-poverty-brief.md:56: S3 adds a negative-poverty-line check that no requirement asks for, while the approved intent fixes the line at 3.0 (P2; fix: remove S3).
  - .cg-docs/plans/2026-11-26-poverty-brief.md:57: S4 plans to lay out the whole-survey check again even though the existing check already covers R2 (P2; fix: keep the existing check unchanged and remove S4).
note: The approved intent chooses the table in the same script; left that design alone. No plan checks were specified to run.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/lenses/simplicity.md
→ Read ~/.agents/skills/cg/principles/P06-smallest-change.md
→ Read .cg-docs/plans/2026-11-26-poverty-brief.md
→ Read .cg-docs/brainstorms/2026-11-27-poverty-brief.md
✱ Glob "**/*.py" in . · 3 matches
✱ Glob "**/evidence/**" in . · 0 matches
✱ Glob ".cg-docs/**" in . · 0 matches
→ Read pipeline.py
→ Read checks/headcount.py
→ Read checks/table.py
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.e3efad148b4723ba.1.json


[exit code: 0]
