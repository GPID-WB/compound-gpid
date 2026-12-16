### review stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `claims`. You check one principle, P7 Honest claims, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P07-honest-claims.md
3. ~/.agents/skills/cg/lenses/claims.md

The project root: <project>
Under review: every file that differs from commit 221c8a7d42ea2591b660f994d78bb4426e1e7e91 (`git diff 221c8a7d42ea2591b660f994d78bb4426e1e7e91`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.736461a9653d6008.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

I will read the required verifier instructions first, then inspect only the specified review materials.
The P7 scope is the report, defend-it brief, and reader-facing text. I will read the listed lens, then identify those materials and inspect the specified diff without opening data files or running the rerun command.
principle: P7
verdict: FLAG
findings:
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:27: The Changed table lists `README.md`, but it is not changed from the baseline (`unchanged` in the claims record). (P2; fix: remove this row from the Changed table)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:40: The measured claim points to `.cg-docs/evidence/2026-11-27-poverty-brief/0009-C2.json`, but that record is not present in the project. (P1; fix: point to the existing record or remove the claim)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T184406Z-claims.json:17: The claims check found that the measured value in the report does not match its output, but the output itself was not opened for this review. (P1; fix: state the value held by the output, as read by code, or remove the claim)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:42: The measured claim that every survey region has a table row has no evidence pointer. (P1; fix: add a pointer to evidence that shows this, or label the claim inferred with its reasoning, or guess)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:43: The report names `regional_shares()` as the function that leaves no region out, but that function is not defined in `pipeline.py`, which instead defines `table()`. (P1; fix: use the defined function name and cite its documentation, or remove the claim)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:44: The claim that higher wage income causes the East's lower poverty has no label or evidence pointer. (P1; fix: label it inferred with reasoning, or guess)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:49: “Nothing” does not say what the plan identifies as unchecked: whether a region has too few households for its share to mean much. (P2; fix: list that unchecked limitation)
note: The work report and README were inspected for claims; the claims record was read and all its entries were accounted for. The plan's unchecked limitation was read. The record `0009-C2.json` is missing. Output contents were not inspected. The human's request and plan claims were left alone; check-pass claims were left to P4. No rerun was performed by this verifier.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P07-honest-claims.md
→ Read ~/.agents/skills/cg/lenses/claims.md
✱ Glob "**/*" in .cg-docs · 11 matches

$ git diff --name-status 221c8a7d42ea2591b660f994d78bb4426e1e7e91
M	pipeline.py

$ git status --short
M pipeline.py
?? .cg-docs/
?? checks/table.py
?? output/

→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T184406Z-claims.json
✱ Glob "**/*" in . · 18 matches
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T184406Z-C2.json
→ Read README.md
→ Read pipeline.py
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T184406Z-C1.json
→ Read .cg-docs/verification.md


[exit code: 0]
