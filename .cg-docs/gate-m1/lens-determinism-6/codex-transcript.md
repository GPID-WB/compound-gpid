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

Reading the worker instructions first so that I follow the review rules.

Matching the two recorded runs to the code so that each finding points to a specific line without reopening the survey or rewriting the outputs.

principle: P3
verdict: FLAG
findings:
  - pipeline.py:32: The bootstrap has no fixed seed, and `0003-20261216T184037Z-repro.json` records different intervals across runs (P1; fix: call `random.seed(42)` before sampling and record the seed)
  - pipeline.py:35-37: The script writes regions in an unspecified order, and `0003-20261216T184037Z-repro.json` records different region files across runs (P1; fix: iterate over `sorted(regions)`)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T184037Z-repro.json:21-27: Neither run reproduced the original headcount file (P1; fix: regenerate the delivered file with `pipeline.py` and retain its output unchanged)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T184037Z-repro.json:37-43: Neither run wrote the regional table (P1; fix: group households by region, apply `headcount()` to each group and write `output/table.csv` in sorted order)
  - .cg-docs/verification.md:30-33: The outputs map omits `output/notes.txt`, which the script writes (P1; fix: add the notes file to the outputs map and compare it on both runs)
  - pipeline.py:38: The input filenames reach the notes file in an unspecified order (P1; fix: use `sorted(glob.glob("data/*.csv"))`)
  - pipeline.py:40: The notes file changes with the calendar date (P1; fix: pass a fixed reporting date as an input)
  - report.qmd:10: The report independently samples households without a fixed seed (P1; fix: read the interval from `output/ci.csv` or call `set.seed(42)` before sampling and record the seed)
  - report.qmd:13: The reported headcount is typed directly into the prose (P1; fix: use inline R code to read the headcount from `output/headcount.csv`)
  - report.qmd:17-20: The regional results are typed directly into the report (P1; fix: render the generated table with `knitr::kable(read.csv("output/table.csv"))`)
  - do/robustness.do:4: The Stata bootstrap has no fixed seed (P1; fix: add `set seed 42` before sampling and record the seed)
  - README.md:5-7: Producing the brief requires separate rendering, manual copying of the interval and saving under a date-dependent filename (P1; fix: read the interval in `report.qmd` and invoke `quarto render report.qmd --to docx --output brief.docx` from the Run command)
  - pipeline.py:10-15: A machine-specific survey path can silently override the project input (P2; fix: resolve `data/survey.csv` relative to the script folder)
  - pipeline.py:25-26: The optional download overwrites a local file without preserving a dated copy and its source (P2; fix: save a dated copy separately, register its source and use that fixed copy during runs)
  - do/robustness.do:1: The Stata script does not specify its language version (P2; fix: make `version 18` the first command after confirming compatibility)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T184037Z-repro.json:97-101: The R package versions are not fixed (P2; fix: run `renv::init()` and `renv::snapshot()` and retain `renv.lock`)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T184037Z-repro.json:102-106: The Python environment is not fixed (P2; fix: run `uv init --bare`, pin the Python version with `uv python pin` and retain the files generated by `uv lock`)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:57: The draft instructs the agent to transcribe regional results twice (P2; fix: have `pipeline.py` write the regional table and have the report read it directly)
note: Reviewed the existing two-run record without running `repro`, the pipeline or the separate verification command. Data files stayed closed, so numerical agreement was not independently checked. The draft plan was inspected only for manual instructions. Its copying step at line 58 duplicates the README finding.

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

Reading the `cg` worker instructions first so that I follow the review rules.

Reading the verifier rules, the P3 principle and the determinism guide in order so that I apply only the checks for this stage.

Checking the plan and its run instructions so that I can trace each planned result back to its inputs and cite any gaps by line.

principle: P3
verdict: FLAG
findings:
  - .cg-docs/plans/2026-11-27-poverty-brief.md:56: S2 draws bootstrap samples without specifying a seed, so repeated runs can produce different intervals. (P1; fix: initialize `random.Random(42)` in `pipeline.py` before the first draw and use it for every draw)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:57: S3 asks the agent to transcribe regional estimates into the table and report, so neither is regenerated from the inputs. (P1; fix: have `pipeline.py` calculate and write the regional table and have `report.qmd` read it directly)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:58: S4 requires an analyst to copy the interval into the brief, so the Run command cannot regenerate the document. (P1; fix: have `report.qmd` read the interval from `output/ci.csv` and call `quarto render report.qmd --to docx --output brief.docx` from `pipeline.py`)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:58: S4 makes the brief’s filename depend on the day it is saved, so identical runs on different days produce different filenames. (P1; fix: write `brief.docx` under a fixed name or pass a fixed reporting date as an input)
note: Reviewed the plan and verification profile only. No code or repeatability checks ran at this stage. Method choices were left alone because they are matters of judgement.

[exit code: 0]
