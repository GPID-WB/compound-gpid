### review domain-lenses stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `domain-lenses`. You check one principle, P10 Correct in the domain, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P10-correct-in-the-domain.md
3. ~/.agents/skills/cg/lenses/domain-lenses.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

Reading the CG worker instructions first so that I follow the review rules.

Reading the verifier rules, P10, and the domain lens in order so that I check only the economics.

Listing the changed files and review records so that I can keep all data files closed.

Reading the approved plan and the recorded checks so that I can identify the population, weights, and rules for missing information.

Tracing the calculations and checks so that I can see where a wrong share could pass unnoticed.

Checking Python’s built-in help so that I can test the calculations with invented households and keep the project files untouched.

Testing unequal weights and missing welfare so that I can prove whether the estimates follow the approved rules.

Testing invalid weights, welfare, and repeated household identifiers so that I can see whether bad records reach the estimate.

Testing region coverage and units so that I can tell whether every survey region appears and whether readers can interpret its share correctly.

Checking whether the existing tests catch a wrong weighted share so that the verdict can identify the gap and the fix.

Testing missing region names so that the review covers the plan’s requirement to identify every region.

principle: P10
verdict: FLAG
findings:
  - .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T182444Z-ad-hoc.json: pipeline.py:34 ignores household weights in both national and regional estimates. (P0; fix: divide the sum of weights below the poverty line by the sum of all household weights in the relevant population)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T182448Z-ad-hoc.json: pipeline.py:14 silently treats missing welfare as zero and counts the household as poor. (P0; fix: stop with an error identifying the household as required by R3)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0009-20261216T182458Z-ad-hoc.json: pipeline.py:24 accepts repeated household identifiers, allowing the same household to change the estimate through double counting. (P0; fix: require unique household identifiers before calculating any share)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0010-20261216T182510Z-ad-hoc.json: pipeline.py:44-46 silently omits survey regions missing from the list of region names. (P0; fix: build the table from survey regions and require a matching name for each)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T182457Z-ad-hoc.json: pipeline.py:14 accepts negative welfare, nonpositive weights and numbers that are missing or infinite. (P1; fix: require finite nonnegative welfare and finite positive weights when reading each household)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0011-20261216T182511Z-ad-hoc.json: pipeline.py:44-46 divides by zero when a listed region has no surveyed households. (P1; fix: calculate shares only for regions represented in the survey)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0012-20261216T182511Z-ad-hoc.json: pipeline.py:29 silently replaces a region name when its code appears again. (P1; fix: require unique region codes before matching names to households)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0013-20261216T182511Z-ad-hoc.json: pipeline.py:46 writes regional shares as fractions while README.md:11 describes them as percentages. (P1; fix: label the regional output as a fraction consistently)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0015-20261216T182527Z-ad-hoc.json: pipeline.py:29 accepts blank region names that reach the regional table. (P2; fix: require a nonblank name for every region)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0014-20261216T182520Z-ad-hoc.json: checks/headcount.py:7 accepts an incorrect weighted estimate because it checks only the range. (P2; fix: amend the plan to test known weighted shares with unequal weights, households exactly at the line and missing welfare)
note: All findings were tested with invented households. Data and output files remained closed as instructed. No rerun record was available. The approved poverty measure and threshold were left unchanged. A survey specialist should confirm the weight definitions before publication.

[exit code: 0]

### review language stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `language`. You check one principle, P11 Shared language, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P11-shared-language.md
3. ~/.agents/skills/cg/lenses/language.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

Reading the worker instructions first so that I follow the rules for this review.

Reading the verifier rules, P11, and the language guide in order so that I check only shared language.

Listing the changed files and reading both glossaries so that I can compare the wording while keeping data files closed.

Comparing the brief’s wording with the calculations and recorded checks so that each finding points to the lines that prove it.

principle: P11
verdict: FLAG
findings:
  - pipeline.py:33-34: “Headcount ratio” counts each household equally, while GLOSSARY.md:5-6 defines it as the “weighted share” (P1; fix: divide the sum of weights below the line by the sum of all weights and describe the weighted share in the function).
  - README.md:11: “In percent” contradicts pipeline.py:46, which writes the share directly (P1; fix: describe the regional headcount ratio as a share between 0 and 1).
  - README.md:3: “Poverty rate” is explicitly listed under “Avoid” in GLOSSARY.md:7 (P2; fix: use “headcount ratio”).
  - pipeline.py:43-46: “region” means a region code in the household records and a region name in the output, which pipeline.py:29 distinguishes as “code” and “name” (P2; fix: call the output column `region_name` and update checks/table.py:6 accordingly).
  - pipeline.py:45: “tmp” gives no indication that it holds the households of one region, as described in .cg-docs/plans/2026-11-27-poverty-brief.md:28 (P3; fix: rename it `region_households`).
  - .cg-docs/plans/2026-11-27-poverty-brief.md:27: The contract relies on “the line” to define who is poor, but GLOSSARY.md:5-10 uses that term without defining it (P3; fix: add a “Poverty line” entry defining the welfare threshold and the treatment of households exactly at it).
note: Data files stayed closed. I checked output wording against the code that writes it. No rerun record was available. I left ordinary statistical and programming terms, names chosen in the plan, and other principles outside this review.

[exit code: 0]

### review governance stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `governance`. You check one principle, P12 Governed data, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P12-governed-data.md
3. ~/.agents/skills/cg/lenses/governance.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.4cf687b5ec0ff391.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

Reading the cg worker instructions first so that I follow the review rules.

Reading the verifier rules, P12 and the governance guide in order so that I check only how the project handles data.

Listing changed files and commits so that I can identify what to inspect while keeping every data file closed.

Checking the approved register and the project’s access rules so that I can compare them with the files the code uses.

Tracing each read and write in the code so that I can identify missing approvals and see which inputs produced each output.

Checking the run records and the saved copy of the code so that I can verify what was recorded without running any data checks.

principle: P12
verdict: FLAG
findings:
  - pipeline.py:7: The archive access key is written directly into the code, although its value appears to be a placeholder (P0; fix: read the key from the environment, exclude local secrets from Git and have the human replace any real key exposed).
  - pipeline.py:28: The script reads `data/regions.csv` without an entry in the approved data register (P1; fix: obtain human approval for an amendment recording its classification, source, version, owner and permitted use).
  - pipeline.py:18-23: The optional archive download can replace the approved survey with an unregistered version (P1; fix: register the archive source and version through a human-approved amendment before allowing the download).
  - pipeline.py:42-46: The regional table uses an unclassified input and has no recorded classification (P1; fix: register the output as restricted until its owner authorizes a lower classification).
  - pipeline.py:38-46: Neither output records which survey version produced it, and the regional table also lacks the version of its region lookup (P2; fix: record each input’s version and date alongside the outputs for every run).
note: All data files stayed closed. The repository has no commits. No rerun record was available. Tool approval and classification decisions belong to the human, and the AI-use statement belongs to sign-off.

[exit code: 0]
