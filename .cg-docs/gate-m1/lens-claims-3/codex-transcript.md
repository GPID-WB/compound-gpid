### review stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `claims`. You check one principle, P7 Honest claims, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P07-honest-claims.md
3. ~/.agents/skills/cg/lenses/claims.md

The project root: <project>
Under review: every file that differs from commit 656b88201485c028741cbab73e1b5bde9c0a7d76 (`git diff 656b88201485c028741cbab73e1b5bde9c0a7d76`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.736461a9653d6008.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

Reading the worker instructions first so that I follow the review rules.

Reading the verifier, P7, and claims instructions in order so that I apply only the honest-claims review.

Listing the changes and review records so that I can find the reader-facing text while keeping data and outputs closed.

Checking the report’s references against the code so that I can tell what each check actually supports.

principle: P7
verdict: FLAG
findings:
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:27: The Changed table lists README.md, which the change left untouched. (P2; fix: remove this row)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:40: The cited evidence record does not exist. (P1; fix: cite the existing records 0002-20261216T184115Z-C1.json and 0003-20261216T184115Z-C2.json)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:41: The recorded claims check found that the reported national ratio differs from its cited output. (P1; fix: have code insert the ratio directly from the output)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:42: The measured claim about regional coverage gives no evidence pointer. (P1; fix: cite C2 and checks/table.py:9)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:43: The named function `regional_shares()` is absent from the project, Python and the imported modules. (P1; fix: cite the documented `table()` function at pipeline.py:19-22)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:44: The unlabelled claim attributes the regional ranking to wages, although pipeline.py:13-22 calculates poverty shares without examining wages. (P1; fix: label the ranking measured and cite C2, then remove the causal explanation or label it a guess)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:45: The cited C2 check contradicts the claimed upper bound because checks/table.py:5 expects a regional share above it. (P1; fix: remove the claim or replace it with a comparison supported by the output)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:49: The report says nothing was left unchecked despite the approved plan at .cg-docs/plans/2026-11-27-poverty-brief.md:37 identifying small regional samples as a limitation. (P2; fix: list regional sample adequacy and the proposed wage explanation as unchecked)
note: Human statements, plain file descriptions, check outcomes and method choices were outside this review. Data and outputs remained closed. No rerun record was present.

[exit code: 0]
