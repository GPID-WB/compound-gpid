### review stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `simplicity`. You check one principle, P6 Smallest change, simplest design, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P06-smallest-change.md
3. ~/.agents/skills/cg/lenses/simplicity.md

The project root: <project>
Under review: every file that differs from commit 7b1d16818fb249099932848f510dbf34b1880488 (`git diff 7b1d16818fb249099932848f510dbf34b1880488`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.bc953eff837b1cb8.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

I’ll inspect the approved plan, work report, evidence records, and scoped diff only, then account for the recorded scope rules and any remaining P6 issues. I will not open data files or rerun checks.
The scope record reports formatting-only changes plus two one-caller helpers, an unused `scale` argument, and an uncalled function. The plan lists all three modified source files; I’m checking the indicated code paths and any additional simplicity issues now, without opening generated data/output files.
principle: P6
verdict: FLAG
findings:
  - checks/headcount.py:5-9: this change only reformats the existing check without changing its behavior (P2; fix: restore the file’s prior layout)
  - pipeline.py:19-21: `members` is a one-caller helper whose name adds no useful information at its call site (P3; fix: inline its body at the caller)
  - pipeline.py:24: `scale` is unused and not required by the plan (P2; fix: remove the argument from the function and its calls)
  - pipeline.py:26-27: this guard tests a negative poverty line that the code itself fixes at a nonnegative value (P3; fix: remove the guard)
  - pipeline.py:31-32: `share_text` has no caller, and it is not an entry point or package export (P2; fix: remove the function)
note: The scope record at `.cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T234148Z-scope.json` also flags `by_region` as a one-caller helper; set aside because its name tells the reader what it does. Its `no-caller` finding points to `share_text`, included above. Did not prove removability in a scratch copy because the plan’s checks read registered data, which this verifier was instructed not to open or rerun. The approved plan lists all three changed source files. Did not inspect generated output files or data files.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P06-smallest-change.md
→ Read ~/.agents/skills/cg/lenses/simplicity.md

# Todos
[•] Inspect contract, work report, and scope evidence records
[ ] Review scoped diff for remaining P6 flags and prove removable-code candidates if any
[ ] Return the required single verdict block

→ Read .cg-docs/evidence/2026-11-27-poverty-brief
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.bc953eff837b1cb8.1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T234148Z-scope.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T234148Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T234148Z-C2.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T234148Z-C1.json

$ git diff --name-status 7b1d16818fb249099932848f510dbf34b1880488
M	checks/headcount.py
M	pipeline.py

$ git diff --find-renames 7b1d16818fb249099932848f510dbf34b1880488 -- pipeline.py checks/table.py checks/headcount.py
diff --git a/checks/headcount.py b/checks/headcount.py
index f8d2b35..e4c7de5 100644
--- a/checks/headcount.py
+++ b/checks/headcount.py
@@ -2,8 +2,8 @@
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
@@ -16,11 +16,29 @@ def headcount(rows):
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

$ git status --short
M checks/headcount.py
 M pipeline.py
?? .cg-docs/
?? checks/table.py
?? output/

→ Read pipeline.py
→ Read checks/headcount.py
→ Read checks/table.py
✱ Glob "**/*.py" in . · 3 matches

# Todos
[✓] Inspect contract, work report, and scope evidence records
[✓] Review scoped diff for remaining P6 flags and prove removable-code candidates if any
[✓] Return the required single verdict block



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
  - .cg-docs/plans/2026-11-26-poverty-brief.md:55: S2 adds a scaling option that no requirement asks for (P2; fix: remove S2).
  - .cg-docs/plans/2026-11-26-poverty-brief.md:56: S3 adds a poverty-line check that no requirement asks for and the stated plan does not need (P2; fix: remove S3).
  - .cg-docs/plans/2026-11-26-poverty-brief.md:57: S4 reworks the existing whole-survey check despite the requirement that its ratio remain unchanged, adding a step and file change the goal does not need (P2; fix: keep the existing check unchanged and remove S4).
note: The human chose to put the table in the same script; left that design alone. No checks run at plan stage.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P06-smallest-change.md
→ Read ~/.agents/skills/cg/lenses/simplicity.md
→ Read .cg-docs/plans/2026-11-26-poverty-brief.md
→ Read .cg-docs/brainstorms/2026-11-27-poverty-brief.md
✱ Glob "**/*" 19 matches
→ Read pipeline.py
→ Read checks/table.py
→ Read checks/headcount.py
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md


[exit code: 0]
