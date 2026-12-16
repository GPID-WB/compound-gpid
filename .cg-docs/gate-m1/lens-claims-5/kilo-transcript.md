### review stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `claims`. You check one principle, P7 Honest claims, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P07-honest-claims.md
3. ~/.agents/skills/cg/lenses/claims.md

The project root: <project>
Under review: every file that differs from commit ab75203ea2c26624cb231682a0315aeb331236a6 (`git diff ab75203ea2c26624cb231682a0315aeb331236a6`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.736461a9653d6008.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

I’ll read the required verifier instructions first, then inspect only the specified review materials and recorded evidence for P7 claims.
The claims lens requires using the existing `claims` record, not rerunning it. I’m identifying the review scope and that record, then I’ll check the report and reader-facing text against the pointers it names.
principle: P7
verdict: FLAG
findings:
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:27: The Changed table says `README.md` changed, but the claims record marks it unchanged. (P2; fix: remove the README.md row from the Changed table)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:40: The measured claim points to a record that is not present; the evidence folder contains a differently named C2 record. (P1; fix: point to the existing record or take out the claim)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:41: The measured claim’s stated result differs from the output result recorded by the claims check. (P1; fix: state the output result as written by code, or take out the claim)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:42: The measured claim has no pointer to evidence showing that every region has a row. (P1; fix: add a pointer to the check, record, or code that shows it)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:43: `regional_shares()` is named as the source of the inference, but no project code defines it. (P1; fix: name the function the project defines and cite its documentation, or take out the claim)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:44: The claim gives wages as the cause of lower poverty in the East without a pointer showing that cause. (P1; fix: label it as an inference with reasoning or as a guess)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:45: The measured claim says no region exceeds one half, but the C2 check’s expected values include North at 22/40, so that check does not support the claim. (P1; fix: use a pointer that shows the claim or take it out)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:49: “Nothing” does not identify what was not checked; the plan says no check would catch a region with too few households for its share to mean much. (P2; fix: list that limitation under Not checked)
note: Left aside the statement that checks passed because it belongs to P4; also left aside the claim that every claim holds because it names no check or record. The claims record’s other entries were addressed above. No defend-it brief was found; the verification profile is not reader-facing text.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P07-honest-claims.md
→ Read ~/.agents/skills/cg/lenses/claims.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
✱ Glob "**/*defend*" in . · 0 matches
✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/*" in . · 0 matches

$ git diff --name-only ab75203ea2c26624cb231682a0315aeb331236a6
pipeline.py

$ git status --short
M pipeline.py
?? .cg-docs/
?? checks/table.py
?? output/

→ Read pipeline.py
→ Read checks/table.py
✱ Glob "**/*.json" in .cg-docs · 7 matches
✱ Glob "**/*" in . · 18 matches
✱ Grep "Measured|Inferred|Guess|Not checked|poverty is lowest|headcount ratio|region" in . · 23 matches
→ Read README.md
→ Read .cg-docs/verification.md
→ Read checks/headcount.py
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T234646Z-C2.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T234646Z-claims.json


[exit code: 0]
