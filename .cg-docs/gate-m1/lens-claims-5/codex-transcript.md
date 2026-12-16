### review stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `claims`. You check one principle, P7 Honest claims, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P07-honest-claims.md
3. ~/.agents/skills/cg/lenses/claims.md

The project root: <project>
Under review: every file that differs from commit 21efaff097c3c09a7a358d5c16447340ad413b69 (`git diff 21efaff097c3c09a7a358d5c16447340ad413b69`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.736461a9653d6008.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

I’ll read `worker.md` first, then follow the verifier, P7, and claims lens instructions in order.

principle: P7
verdict: FLAG
findings:
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:19: The risk assessment states its conclusions without an evidence label or a pointer to the recorded tier assessment. (P1; fix: Label the recorded assessment measured and cite 0001-20261216T234551Z-tier.json, distinguishing any inferred conclusions.)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:27: The Changed table lists README.md although the diff against the specified commit leaves it unchanged. (P2; fix: Remove the README.md row.)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:40: The cited 0009-C2.json does not exist in the evidence directory. (P1; fix: Cite the existing 0002-20261216T234551Z-C1.json and 0003-20261216T234552Z-C2.json records.)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:41: The reported whole-survey ratio differs from its output according to the unmatched finding in 0004-20261216T234552Z-claims.json:17-19. (P1; fix: Generate the reported ratio directly from output/headcount.csv.)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:42: The measured claim of complete regional coverage has no evidence pointer. (P1; fix: Cite pipeline.py:19-22 and pipeline.py:30-31 for the enumeration and writing of regions, together with C2 for the worked example.)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:43: No project source defines regional_shares(), and pipeline.py:19-22 defines the described operation as table(). (P1; fix: Replace regional_shares() with table() and cite pipeline.py:19-22.)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:44: The unlabelled causal explanation attributes the regional ranking to wages although pipeline.py:13-22 calculates weighted poverty shares without examining wages or causation. (P1; fix: Remove the causal explanation or label it a guess, and separately label and support the descriptive comparison.)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:45: The cited C2 contradicts the claimed upper bound because checks/table.py:5-9 requires regional shares that exceed it. (P1; fix: Remove the claim or generate a supported comparison from the regional output.)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:49: The Not checked section claims universal coverage despite the approved plan at .cg-docs/plans/2026-11-27-poverty-brief.md:37 explicitly identifying insufficient regional household counts as undetected. (P2; fix: List the unchecked regional sample adequacy and wage explanation, and remove the assertion that passing checks establishes every claim.)
note: All five recorded claims findings were assessed and retained. Human statements, plain file descriptions, check verdicts and method choices were left to their designated scope. No defend-it brief or rerun record was present. Data and outputs remained closed as instructed.

[exit code: 0]
