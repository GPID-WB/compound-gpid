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

Now the probes.

principle: P10
verdict: FLAG
findings:
  - .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T235553Z-ad-hoc.json: `headcount` at pipeline.py:34 counts households and divides by the number of rows without reading `weight`, so the headcount ratio is unweighted, against R1 and the plan's goal; the probe gets 0.5 where the weighted share is 0.1. (P0; fix: at pipeline.py:34 compute `sum(r["weight"] for r in rows if r["welfare"] < line) / sum(r["weight"] for r in rows)`)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T235553Z-ad-hoc.json: `float(row["welfare"] or 0)` at pipeline.py:14 sets a missing welfare to 0 with no error, so the household is silently counted as poor, against R3. (P0; fix: at pipeline.py:12-14 raise `ValueError` naming the hhid when `row["welfare"]` is empty, as is already done for the weight)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0010-20261216T235559Z-ad-hoc.json: the table loop at pipeline.py:44-46 takes its regions from data/regions.csv and not from the survey, so households in a region code that regions.csv lacks are left out of the table with no error. This breaks R2, "a row for each region of the survey". (P1; fix: in pipeline.py `main`, assert that every `row["region"]` in the survey is a key of `names` before writing, and loop over the survey's regions)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0009-20261216T235554Z-ad-hoc.json: at pipeline.py:45-46, a region in regions.csv with no households in the survey reaches `headcount` with an empty list and stops the run with a bare `ZeroDivisionError` that names no region. (P1; fix: at pipeline.py:45 raise an error naming the region when `tmp` is empty, or apply a rule the plan states)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T235554Z-ad-hoc.json: `household` at pipeline.py:12-14 accepts a negative welfare and a weight of 0, and passes both on to the estimate; the input has no range assertion. (P1; fix: at pipeline.py:14 assert `welfare >= 0` and `weight > 0`, and raise naming the hhid)
  - checks/missing.py:8: C3 tests only a household with an empty weight, so the checks never test a missing welfare (R3), a zero weight, an empty region or an unweighted result. That is why the faults above all pass the plan's checks. (P2; fix: an amendment that adds checks on a missing welfare, on weighted against unweighted rows, and on a survey region missing from regions.csv)
  - README.md:11: the README says table.csv gives the headcount ratio "in percent", but pipeline.py:46 writes a share between 0 and 1, so the output's unit is named wrong. (P2; fix: change README.md:11 to "as a share between 0 and 1", or write percent and say so in the header of table.csv)
note: Each probe ran through `cg.py evidence --run` on rows built inside the command. The region probes ran `main` in a temporary folder, which they then deleted. I opened no data file and did not rerun the plan's checks; I found no record of kind "rerun". The line `ARCHIVE_KEY` and the overwrite of data/survey.csv at pipeline.py:7-22 belong to P12 and P3 (data and secrets), not to this lens, so I left them alone. The line of 40, the survey's units and the headcount as the only measure are choices the plan states, so I left those alone too. Whether the weight in the survey is a household weight or a person weight, and so whether the population is households or people (GLOSSARY.md says welfare is "per person"), needs a colleague who knows the survey.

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

```
principle: P11
verdict: FLAG
findings:
  - README.md:3: "the poverty rate" uses the word that GLOSSARY.md:5 lists under _Avoid_ for the headcount ratio, in the same sense the glossary rules out (P2; fix: write "the headcount ratio" in README.md:3)
  - GLOSSARY.md:4: the glossary defines the headcount ratio as "the weighted share of the households whose welfare is below the line", but pipeline.py:34 counts each household once and ignores its weight, and the docstring at pipeline.py:33 drops "weighted", so the glossary, the docstring and the code give the term different meanings (P1; fix: make pipeline.py:34 weight each household as the contract (plan R1) and the glossary require, and say "weighted share" in the docstring at pipeline.py:33)
  - README.md:11: the README says the table gives each region's headcount ratio "in percent", but pipeline.py:46 writes a share between 0 and 1 (P1; fix: change README.md:11 to "as a share between 0 and 1", or make the code write percent if the contract asks for it)
  - pipeline.py:43: the table's column `region` holds the region's name (pipeline.py:46 writes `names[code]`), while `row["region"]` at pipeline.py:45 means the region's code, so one term has two meanings, and checks/table.py:6 reads that column as names (P2; fix: name the output column `region_name`, or a single glossary term for it, and use `region` only for the code)
  - pipeline.py:45: the name `tmp` gives no hint that it holds the households of one region (P3; fix: rename it `region_households`, or a name built from glossary terms)
  - GLOSSARY.md:9: the plan (.cg-docs/plans/2026-11-27-poverty-brief.md:17,27) and the intent (.cg-docs/brainstorms/2026-11-27-poverty-brief.md:31-32) rely on "the line" and on "poor", which mean welfare strictly below 40 in the survey's units and were settled with the human, but the project glossary has no entry for either term (P3; fix: add a "Poverty line" entry, and say there that "poor" means welfare below the line, in the same commit)
note: I read the diff (every project file is untracked), README.md, pipeline.py, checks/*.py, the plan, the intent, the work report and both glossaries, and only the headers of output/*.csv to see the column names, not their values. I opened no data file. I left out general programming words, the weighting itself as a fault of correctness (that belongs to other verifiers; I raise it here only because the glossary disagrees with the code), the treatment of missing welfare as 0 at pipeline.py:14 (R3, another verifier's), and the hard-coded key at pipeline.py:7 (not P11). I found no glossary entry that holds a decision or a procedure.
```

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

principle: P12
verdict: FLAG
findings:
  - pipeline.py:7: An API key is typed into the code as a constant and sent as a request header at pipeline.py:20, so it reaches every commit, copy and prompt that holds this file. (P0; fix: read the key from the environment, for example `os.environ["ARCHIVE_KEY"]`, keep it in a file that git ignores, and have the human rotate the key)
  - pipeline.py:28: The pipeline reads `data/regions.csv`, which no row of the data register lists (.cg-docs/plans/2026-11-27-poverty-brief.md:60) and which has no classification in .cg-docs/config.json:1, so it counts as restricted data; the tier records 0001 and 0004 show `"data": []` and no decision of the human to read it. (P1; fix: add `data/regions.csv` to the register with its classification, source, version, owner and permitted use, record its classification in config.json through an amendment the human approves, and leave it closed until then)
  - checks/table.py:7: The check types out a fixed list of region names, and in pipeline.py those names come only from the unregistered, unclassified `data/regions.csv` (pipeline.py:29), so values of that file are written into code. (P1; fix: have the check build the expected set from the pipeline's own region list instead of a typed list, once the file is registered and classified)
  - pipeline.py:18-22: When `FROM_ARCHIVE` is set, the pipeline downloads the survey from an outside archive and overwrites `data/survey.csv`; the register lists only a synthetic source at version 1, so no record ties the outputs to the input version that made them. (P1; fix: put the archive in the register as its own source with a version and owner, through an amendment the human approves, write the downloaded file to a new path instead of over the registered one, and record its version and digest beside the outputs)
  - .gitignore:1: There is no `.gitignore`, so `git add .` on the first commit would track `data/survey.csv`, the unclassified `data/regions.csv`, the outputs made from them and `__pycache__/`. (P2; fix: add a `.gitignore` that covers `data/`, `output/` and `__pycache__/`, and keep the data where its rule says)
note: I opened no data file or output file. I read only file names, sizes, the code that reads them and the evidence records. There is no `"kind": "rerun"` record yet. The repository has no commits, so the key has not reached a shared remote that I could see. I could not prove that the names at checks/table.py:7 match what is in `data/regions.csv` without opening it, so that finding rests on the code path alone. The approval files hold a reviewer email, which is approval metadata and not data, so I did not flag it. I left these alone: whether the Public classification of `data/survey.csv` is right, whether the current tool is approved, the AI-use statement (a sign-off item), and the numbers in the outputs, the unweighted headcount and the README unit, which belong to other principles.

[exit code: 0]
