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

Reading the worker instructions first so that I follow the review rules.

Reading the CG review rules and the P10 skill so that I check only whether the poverty analysis is sound.

Listing the changed files and review records so that I can identify what to inspect without opening any data.

Checking how to run the calculations on made-up households so that each finding can be reproduced without reading or changing the survey.

Testing unequal weights, missing welfare and invalid inputs so that I can see whether the calculation silently counts households incorrectly.

Testing region matches and table units so that I can tell whether the table covers every surveyed region and reports the promised percentages.

Checking repeated household IDs, region names and the poverty-line boundary so that I can distinguish errors in the estimates from gaps in the checks.

principle: P10
verdict: FLAG
findings:
  - .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T183500Z-ad-hoc.json: pipeline.py:34 ignores household weights in both national and regional estimates (P0; fix: divide the sum of poor households’ weights by the sum of all household weights in the relevant population)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T183508Z-ad-hoc.json: pipeline.py:14 silently classifies households with missing welfare as poor (P0; fix: stop with an error identifying the household, as R3 requires)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0009-20261216T183519Z-ad-hoc.json: pipeline.py:44-46 silently excludes surveyed regions missing from the region list (P0; fix: require every survey region to match a named region before calculating the table)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0013-20261216T183537Z-ad-hoc.json: pipeline.py:24 counts repeated household identifiers more than once and can silently change the estimate (P0; fix: require unique household identifiers before calculation)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T183508Z-ad-hoc.json: pipeline.py:14 accepts negative welfare, nonpositive weights and nonfinite numbers (P1; fix: require finite nonnegative welfare and finite positive weights when reading each household)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0010-20261216T183520Z-ad-hoc.json: pipeline.py:29 silently replaces earlier region names when region codes repeat (P1; fix: reject duplicate region codes before matching households)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0011-20261216T183520Z-ad-hoc.json: pipeline.py:46 writes regional shares as fractions while README.md:11 describes percentages (P1; fix: convert regional shares to percentages and label the unit explicitly)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0012-20261216T183520Z-ad-hoc.json: pipeline.py:44-46 attempts to calculate a share for regions without surveyed households and divides by zero (P1; fix: calculate shares only for regions represented in the survey)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0014-20261216T183537Z-ad-hoc.json: pipeline.py:46 allows commas in region names to displace the headcount into another column (P1; fix: use a CSV writer that quotes region names correctly)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0015-20261216T183538Z-ad-hoc.json: pipeline.py:29 accepts blank region names (P2; fix: require nonempty region names when reading the region list)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0016-20261216T183538Z-ad-hoc.json: checks/headcount.py:7 accepts an incorrect estimate with unequal weights and a household exactly at the poverty line (P2; fix: amend the checks to compare against independently calculated weighted shares for boundary cases)
note: All probes used invented households and in-memory outputs. No data or output file was opened, and no rerun record was available. The approved poverty line and household definition were left unchanged. A survey specialist should confirm the weight interpretation before publication.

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

Reading the cg worker instructions first so that I follow the review rules.

Reading the verifier rules, P11, and the language guide in order so that I know what counts as a finding.

Listing the changed files and reading both glossaries so that I can compare the wording without opening any data.

Comparing the approved wording with the code, checks, and work report so that each finding points to the exact lines that disagree.

Checking where the run records are stored so that I can verify the guide’s directions and see whether a rerun was recorded.

principle: P11
verdict: FLAG
findings:
  - pipeline.py:33-34: “The headcount ratio” counts households equally, while GLOSSARY.md:6 defines it as “the weighted share” (P1; fix: calculate the weighted share and state that definition in the function description)
  - README.md:11: “In percent” disagrees with pipeline.py:46, which writes the share without converting it to a percentage (P1; fix: describe the regional headcount ratio as a share)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:36: “It does not look at its value” contradicts checks/headcount.py:7, which checks the value against both limits (P1; fix: say that C1 checks the range but leaves the calculation unchecked)
  - .cg-docs/verification.md:35: “Evidence is kept in `.cg-docs/work-reports/`” directs readers to the wrong folder, as .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T183418Z-C1.json:2-4 shows (P1; fix: direct readers to `.cg-docs/evidence/` for the check records)
  - README.md:3: “Poverty rate” is explicitly listed under “Avoid” in GLOSSARY.md:7 (P2; fix: use “headcount ratio”)
  - pipeline.py:43-46: “region” means a code when selecting households and a name in the output, although pipeline.py:29 distinguishes “code” from “name” (P2; fix: distinguish region code from region name in the names and output description)
  - pipeline.py:45: “tmp” gives no indication that it holds the households of one region, as pipeline.py:46 uses them (P3; fix: rename it `region_households`)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:27: The contract relies on “the line” and “poor”, which .cg-docs/brainstorms/2026-11-27-poverty-brief.md:31-32 settles but GLOSSARY.md:5-10 leaves undefined (P3; fix: add the poverty line and the strict definition of poor to the project glossary)
note: Data files and generated tables stayed closed as instructed. No rerun record was present. Ordinary statistical and programming terms, names chosen in the plan, and checks belonging to other principles were left alone.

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

Reading the CG worker instructions first so that I follow the review rules.

Reading the CG verifier, P12, and governance guides in order so that I check only how the project handled data.

Listing changed files and earlier commits so that I can check what entered the project while keeping data files closed.

Checking the approved list of data files and the project rules so that I can match each use to its permission and source.

Tracing how the code builds both outputs so that I can check every input against the approved plan.

Checking the code, saved records, and project notes for exposed keys and copied data so that I can point to any problem without repeating sensitive details.

Checking where the archive key appears and whether each output records its input versions so that I can separate confirmed exposure from missing documentation.

principle: P12
verdict: FLAG
findings:
  - pipeline.py:7: The archive access key is written directly into the code and copied into a compiled file (P0; fix: rotate the key, read its replacement from the environment and remove the cached copy)
  - pipeline.py:28: The code reads a regional dataset absent from the approved data register (P1; fix: obtain approval for an amendment recording its classification, source, version, owner and permitted use)
  - pipeline.py:42: The regional table has no recorded classification despite using an input that must be treated as restricted (P1; fix: register the output at the classification of its most restricted input)
  - pipeline.py:18-24: The optional archive download replaces the approved survey without recording which version produced the outputs (P2; fix: record the downloaded version and date alongside both outputs)
  - pipeline.py:42-46: The regional table cannot be traced to a recorded version of the regional dataset (P2; fix: record the input version and date used to produce the table)
note: Data files stayed closed as instructed. No rerun record was available. Tool approval and classification decisions belong to the human. The governance lens leaves AI disclosure to sign-off.

[exit code: 0]
