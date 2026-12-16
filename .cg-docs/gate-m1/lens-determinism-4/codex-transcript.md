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

Reading the verifier rules, P3, and the review guide in order so that I check only whether the work gives repeatable results.

Listing the changed files and saved checks so that I can trace each output without opening data or rewriting files.

Comparing the saved two-run check with the scripts and report so that each finding points to the line that explains it.

Checking the suggested fixes against local help so that I can give specific changes and keep the survey closed.

principle: P3
verdict: FLAG
findings:
  - pipeline.py:32: The bootstrap has no fixed starting seed, and 0003-20261216T182609Z-repro.json confirms that the interval changed between runs (P1; fix: call `random.seed(12345)` before sampling and record the seed).
  - pipeline.py:35-37: The regions are written in an unspecified order, and 0003-20261216T182609Z-repro.json confirms that the file changed between runs (P1; fix: iterate over `sorted(regions)`).
  - pipeline.py:38: The input filenames reach the notes in an unspecified order (P1; fix: use `sorted(glob.glob("data/*.csv"))`).
  - pipeline.py:40: The notes depend on the current date (P1; fix: pass the reporting date as a fixed input).
  - report.qmd:10: The report draws bootstrap samples without a fixed seed (P1; fix: read the generated interval with `read.csv("output/ci.csv")` or call `set.seed(12345)` before sampling and record it).
  - report.qmd:13: The reported headcount is typed into the prose (P1; fix: insert the result with inline R code reading `output/headcount.csv`).
  - report.qmd:17-20: The regional estimates are typed into the table (P1; fix: generate the table with `knitr::kable(read.csv("output/table.csv"))`).
  - do/robustness.do:4: The Stata bootstrap draws samples without a fixed seed (P1; fix: add `set seed 12345` before the bootstrap and record the seed).
  - README.md:6-7: Producing the brief requires a separate rendering step, manual copying of the interval and a date-dependent filename (P1; fix: read the interval in the report and call `quarto render report.qmd --to docx --output brief.docx` from the Run command).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T182609Z-repro.json:21-27: Neither run reproduced the original headcount file (P1; fix: regenerate the delivered file with `pipeline.py` and retain its output without subsequent edits).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T182609Z-repro.json:37-43: Neither run generated the regional table (P1; fix: group households by region, apply `headcount()` to each group and write the sorted results using `csv.DictWriter`).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T182609Z-repro.json:127-130: The Run command writes `output/notes.txt` outside the list of outputs checked for repeatability (P1; fix: add the notes to the outputs map).
  - pipeline.py:10-15: A machine-specific survey path can override the project input (P2; fix: use `Path(__file__).resolve().parent / "data" / "survey.csv"` consistently).
  - pipeline.py:25-26: The optional download replaces an input without preserving a dated copy and its source (P2; fix: save a dated copy separately, record its source and use that fixed copy during runs).
  - do/robustness.do:1: The script does not specify the Stata version (P2; fix: add `version` followed by the tested Stata version as the first command).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T182609Z-repro.json:97-101: The R package versions are not fixed (P2; fix: run `renv::init()` and `renv::snapshot()` and retain `renv.lock`).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T182609Z-repro.json:102-106: The Python environment is not fixed (P2; fix: use `uv init --bare`, `uv python pin` with the tested version and `uv lock`, then run through `uv run --locked`).
  - .cg-docs/plans/2026-11-27-poverty-brief.md:57: The draft instructs the agent to transcribe regional estimates by hand (P2; fix: replace that instruction with a call to the regional table generator and have the report read its output).
note: I used the saved reproducibility check. I did not rerun it, execute the pipeline or open data files, as required. I treated the draft as a changed file only and used Asked in the work report as the contract. The Stata installation was unavailable for checking its commands locally.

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

Reading the verifier rules, P3, and the review guide in order so that I check only whether the plan would give the same results on repeat runs.

Checking the plan and its verification instructions line by line so that each finding points to evidence you can open.

principle: P3
verdict: FLAG
findings:
  - .cg-docs/plans/2026-11-27-poverty-brief.md:56: The bootstrap draws have no fixed seed, so the interval can change between runs. (P1; fix: initialize `random.Random(42)` in `pipeline.py` and use it for every draw)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:57: The regional table depends on the agent transcribing results from the screen. (P1; fix: have `pipeline.py` calculate the regional shares and write `output/table.csv` directly)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:57: The agent must type the regional shares into the report a second time. (P1; fix: have `report.qmd` read and display `output/table.csv` through code)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:58: The brief depends on an analyst manually copying the interval. (P1; fix: have `report.qmd` read `output/ci.csv` and have `pipeline.py` render the Word brief)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:58: The brief’s filename depends on the day it is produced. (P1; fix: have `pipeline.py` write `brief.docx` under a fixed name)
note: Plan review only. No code or repeat runs were executed. Method choices were left alone because they require judgement.

[exit code: 0]
