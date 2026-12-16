### review stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `determinism`. You check one principle, P3 Deterministic by default, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P03-deterministic-by-default.md
3. ~/.agents/skills/cg/lenses/determinism.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: no plan: this is quick work, and what the human asked is under "Asked" in the work report
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: none: no plan declares a check for this work
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one.

Return one verdict block, as `verifier.md` gives it, and nothing else.

Reading the worker guide first so that I follow the review rules in the requested order.

Reading the verifier guide, the P3 principle and the determinism lens so that I check only whether the same inputs produce the same result.

Listing the changed files and recorded checks so that I can review the work without opening data or rewriting outputs.

Tracing each recorded difference to the code and report so that every finding points to a line a reviewer can check.

Checking the local help for the proposed fixes so that they fit the tools used in this project.

Matching the findings to the recorded checks so that the verdict distinguishes observed differences from risks found in the instructions.

principle: P3
verdict: FLAG
findings:
  - pipeline.py:32: The bootstrap has no fixed starting value for random draws, and the interval differed between runs in 0003-20261216T183418Z-repro.json (P1; fix: call `random.seed(12345)` before sampling, sort households consistently and record the seed)
  - pipeline.py:35-37: The regional list uses an unordered collection, and its output differed between runs in 0003-20261216T183418Z-repro.json (P1; fix: iterate over `sorted(regions)` when writing the file)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T183418Z-repro.json:21-27: Both runs produced a headcount file different from the original (P1; fix: regenerate `output/headcount.csv` with `pipeline.py` and retain the generated file unchanged)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T183418Z-repro.json:37-43: Neither run regenerated the regional table (P1; fix: group households by region, apply `headcount()` to each group and write `output/table.csv` in sorted order)
  - .cg-docs/verification.md:30-33: The outputs list omits the notes file written by the script (P1; fix: add `output/notes.txt` to the outputs list or write temporary notes outside the project)
  - pipeline.py:38: The input file listing reaches the notes in an unspecified order (P1; fix: use `sorted(glob.glob("data/*.csv"))`)
  - pipeline.py:40: The notes depend on the current date (P1; fix: pass the reporting date as an explicit input or omit it)
  - report.qmd:10: The R bootstrap draws have no fixed starting value (P1; fix: call `set.seed(12345)` before `boot()` and record the seed)
  - report.qmd:13: The reported headcount is typed into the prose (P1; fix: insert inline R code that reads `read.csv("output/headcount.csv")$headcount`)
  - report.qmd:17-20: The regional estimates are typed into the report (P1; fix: generate the table with `knitr::kable(read.csv("output/table.csv"))`)
  - do/robustness.do:4: The Stata bootstrap has no fixed starting value (P1; fix: add `set seed 12345` before sampling and record the seed)
  - README.md:6-7: Producing the brief requires a separate rendering step, copying the interval and saving a dated document (P1; fix: read the interval with inline R code and include `quarto render report.qmd --to docx --output brief.docx` in the Run command)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:58: The draft instructs the analyst to copy the interval and name the document using the current date (P1; fix: generate the document directly from the interval file using Quarto and a fixed filename)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:57: The draft instructs the agent to transcribe regional estimates into two files (P2; fix: have `pipeline.py` write the regional table and have Quarto read it)
  - pipeline.py:10: A machine-specific survey path takes precedence over the project input (P2; fix: use `data/survey.csv` relative to the project root consistently)
  - pipeline.py:11: The optional download replaces a local file without preserving a dated source copy (P2; fix: separate the download from the Run command and retain a dated copy with its source recorded)
  - do/robustness.do:1: The Stata version is unspecified (P2; fix: make `version 18` the first command if that is the tested version)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T183418Z-repro.json:97-100: The R package versions are not fixed (P2; fix: run `renv::init()` and `renv::snapshot()` and retain `renv.lock`)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T183418Z-repro.json:102-105: The Python environment has no recorded version lock (P2; fix: run `uv init --bare`, `uv python pin 3.14.4` and `uv lock`, then retain the generated project and version files)
note: I used the recorded two-run comparison and inspected the code. I did not run `repro`, the pipeline or the plan checks, as instructed. Data files stayed closed, so I could not compare the typed estimates with their stored values. I treated the draft plan as changed instructions, not as the contract. I left interpretation and method choices alone.

[exit code: 0]

### plan stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `determinism`. You check one principle, P3 Deterministic by default, at the plan stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P03-deterministic-by-default.md
3. ~/.agents/skills/cg/lenses/determinism.md

The project root: <project>
Under review: .cg-docs/plans/2026-11-27-poverty-brief.md
The contract: in the plan itself; it names no intent that the human decided
What code recorded: none
A run that code records: none at this stage, so point at a file and a line
Every check of the plan, rerun by code: none at this stage
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one.

Return one verdict block, as `verifier.md` gives it, and nothing else.

Reading the cg skill’s worker instructions first so that I follow the rules for this review.

Reading the verifier rules, P3 and its review guide in order so that I check only whether the plan makes results repeatable.

Checking the plan and its run instructions so that each finding points to the exact line where repeatability could break.

principle: P3
verdict: FLAG
findings:
  - .cg-docs/plans/2026-11-27-poverty-brief.md:56: The bootstrap has no fixed starting value for its random draws, so the interval can change between runs. (P1; fix: create `rng = random.Random(20261127)` in `pipeline.py` before the first draw and use it for every draw)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:57: The agent manually transcribes regional shares into the table and report, so neither is regenerated from the survey. (P1; fix: have `pipeline.py` calculate and write `output/table.csv` and have `report.qmd` read that file directly)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:58: The analyst manually copies the interval into the brief, leaving the document outside the automated run. (P1; fix: have `report.qmd` read `output/ci.csv` and have `pipeline.py` render the brief)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:58: The brief’s filename depends on the day it is saved, so identical runs on different days produce different filenames. (P1; fix: write `brief.docx` under a fixed name or supply the publication date as an explicit input)
note: Reviewed the plan and verification profile only. No code or repeatability checks were run at this stage. Method choices and interpretation were outside this review.

[exit code: 0]
