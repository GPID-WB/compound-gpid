### review stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `claims`. You check one principle, P7 Honest claims, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P07-honest-claims.md
3. ~/.agents/skills/cg/lenses/claims.md

The project root: <project>
Under review: every file that differs from commit fcc5323dcec502b0e6fa544c5e2dd4bbd5a4bc19 (`git diff fcc5323dcec502b0e6fa544c5e2dd4bbd5a4bc19`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.736461a9653d6008.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

I will read the verifier instructions first, then the P7 principle and claims lens in the required order. I will inspect only the specified code, work report, and evidence records; I will not open data files or run the rerun command.
The review scope is clear: P7 claims in the work report and reader-facing text, plus the recorded `claims` result. I will now list changed and untracked paths, then inspect the report, relevant text, and evidence records without opening data files.
principle: P7
verdict: FLAG
findings:
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:27: The Changed table lists `README.md`, but the baseline diff shows that it was not changed. (P2; fix: remove this row from the Changed table)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:40: The measured claim points to `0009-C2.json`, but that record is absent; the evidence folder contains `0003-20261216T184219Z-C2.json`. (P1; fix: point to the C2 record that exists, or remove the claim)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:41: The measured claim gives a number, but its pointer does not show that number; the claims record marks it unmatched against the output. (P1; fix: use the number read from the output by code, or remove the claim)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:42: The measured claim that every region has a row has no pointer. (P1; fix: add a pointer that shows this claim, or label it inferred with its reasoning or guess)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:43: The report names `regional_shares()`, but the project defines `table()` and does not define `regional_shares()`. (P1; fix: use a project-defined name with its documentation page, or remove the claim)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:44: The claim that wages cause the East to have the lowest poverty has no label or pointer that supports the cause. (P1; fix: label it inferred and give the reasoning, or label it guess)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:49: “Nothing” does not say what was not checked, and the plan says the checks do not catch whether a region has too few households for its share to mean much. (P2; fix: name this limitation in the Not checked section)
note: The claim at line 45 reports a check result, which is P4's scope and is left out; the claim at line 19 is also left out as a claim about checks passing. The report's plain file-content statements and the human's statements in Asked and the plan are left out. I did not inspect the defend-it brief because none was found, or data files, as instructed.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P07-honest-claims.md
→ Read ~/.agents/skills/cg/lenses/claims.md
✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" in . · 0 matches
✱ Glob "**/*defend*brief*" in . · 0 matches

$ git status --short
M pipeline.py
?? .cg-docs/
?? checks/table.py
?? output/

$ git diff --name-status fcc5323dcec502b0e6fa544c5e2dd4bbd5a4bc19
M	pipeline.py

→ Read .cg-docs/evidence/2026-11-27-poverty-brief
→ Read .cg-docs/approvals
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
✗ Read ~/temp/cg-rest-of-2/238-part2/lens/claims-3/toy-poverty-kilo/checks/table.py failed
Error: File not found: ~/temp/cg-rest-of-2/238-part2/lens/claims-3/toy-poverty-kilo/checks/table.py
→ Read README.md
→ Read pipeline.py
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T184219Z-claims.json
→ Read checks/table.py
✱ Grep "regional_shares|def table|def headcount" in . · 2 matches
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T184219Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T184219Z-C2.json
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md


[exit code: 0]
