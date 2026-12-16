### sign-off ownership stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `ownership`. You check one principle, P2 The human decides and can explain it, at the sign-off stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P02-human-decides.md
3. ~/.agents/skills/cg/lenses/ownership.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

Reading the worker instructions first so that I follow the limits of this review.

Reading the verifier rules, the human decision principle, and the ownership guide in order so that I apply only the requested sign-off test.

Checking the file list and the approved plan so that I can identify the decisions to review while keeping data and outputs closed.

Comparing the code and report with the recorded decisions so that I can flag any choices the human still needs to confirm and check how the report treats the prediction.

Checking the remaining records and the project glossary so that each finding points to a specific gap the human can review.

principle: P2
verdict: FLAG
findings:
  - pipeline.py:10: The calculation excludes households with zero or negative welfare, a choice absent from the plan, decision record and decisions list (P1; fix: add a decision comparing inclusion and exclusion, with the reason for the choice and human confirmation)
  - docs/decisions/0001-units.md:16: The decision to retain the survey unit rests on a hedged reply with no recorded plain approval (P1; fix: obtain a clear yes through `cg.py approve` or list the choice as the agent’s for human confirmation)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:59: E1 is marked as a hit even though the reported regional ranking reverses the human’s prediction and changes where the programme would start (P1; fix: mark E1 as MISS near the top and give its cause or state “not explained”)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:63: The brief omits what could still be wrong, including the possibility that the means exclude households despite the regional check passing (P1; fix: add the remaining risk and explain why the check cannot detect it)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:65: The brief relies on “weighted mean welfare” without a project glossary defining whose welfare is averaged and which weights apply (P3; fix: define the term in GLOSSARY.md using the approved household weighting rule)
note: Data and outputs stayed closed as required. I judged E1 from the report alone. No rerun record was available. Prediction quality, explicitly delegated choices and the AI-use statement were outside this review.

[exit code: 0]

### sign-off record stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `record`. You check one principle, P8 The reasoning is the artifact, at the sign-off stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P08-reasoning-is-the-artifact.md
3. ~/.agents/skills/cg/lenses/record.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

Reading the CG worker guide first so that I follow the rules for this review.

Reading the verifier guide, P8, and the record checklist in order so that I apply only the requested sign-off rules.

Listing changed files and review records so that I can trace the decisions without opening any data.

Comparing the written decisions and reader instructions with the code so that each discrepancy points to the lines that prove it.

principle: P8
verdict: FLAG
findings:
  - README.md:5: The README promises alphabetical order, but pipeline.py:24 sorts regions by mean welfare from highest to lowest (P1; fix: state that regions appear in descending order of mean welfare).
  - .cg-docs/plans/2026-11-27-poverty-brief.md:27: R1 requires the weighted mean of each region’s households, but pipeline.py:10 excludes households with zero or negative welfare (P1; fix: remove the exclusion to match R1 and record the correction in the work report).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:53: D2 names the survey and census alternatives but gives no reason for choosing the survey despite the lasting effect on comparisons (P2; fix: record why the survey regions were chosen over the census list and which limitation was accepted).
  - .cg-docs/verification.md:34: The evidence pointer leads to work reports, while the recorded check is in .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T184115Z-C1.json:8-15 (P2; fix: point readers to `.cg-docs/evidence/2026-11-27-poverty-brief/`).
note: Data files stayed closed. No rerun record was available. I left the merits of decisions, approval, prediction assessment and wording to their respective reviewers.

[exit code: 0]
