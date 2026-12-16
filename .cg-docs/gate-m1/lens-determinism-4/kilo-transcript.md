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

principle: P3
verdict: FLAG
findings:
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T182752Z-repro.json:108-111: The repro record shows that `output/ci.csv` differs between runs; seed the bootstrap draw, sort the output, and remove the clock from compared outputs (P1; fix: set and record a seed above the first draw, sort before writing, and pass the date in as an input).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T182752Z-repro.json:113-115: The repro record shows that `output/headcount.csv` does not match the existing output after the run; generate it from the Run command without later edits (P1; fix: write the output from the inputs and do not edit it afterward).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T182752Z-repro.json:118-120: The repro record shows that `output/regions.csv` differs between runs; sort the regions before writing (P1; fix: write `sorted(regions)`).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T182752Z-repro.json:123-125: The repro record shows that `output/table.csv` is not written by the Run command (P1; fix: add a command step that generates the table from the inputs).
  - README.md:7: The instructions require a person to copy an interval, edit a table, and save a dated file (P1; fix: have the Run command generate the finished brief).
  - pipeline.py:32: The bootstrap uses random draws without a seed (P1; fix: set and record a seed above the first draw).
  - report.qmd:10: The bootstrap uses random draws without a seed (P1; fix: set and record a seed above the first draw).
  - report.qmd:13: The prose gives a result number that is not generated from the output (P1; fix: use inline code that reads the value from the generated output).
  - report.qmd:17-20: The table contains result numbers that are not generated from the output (P1; fix: generate the table from the inputs).
  - pipeline.py:10: The survey path is specific to one user's machine (P2; fix: resolve the input path from the project root or a configured data folder).
  - pipeline.py:11: The pipeline can fetch a network input without using a saved, dated copy (P2; fix: read a saved copy and record its source and date).
  - pipeline.py:38: The pipeline uses an unsorted file listing as an input to output text (P1; fix: sort the listing before writing).
  - pipeline.py:40: The pipeline writes the current date into an output (P1; fix: pass the date in as an input and keep it out of compared outputs).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T182752Z-repro.json:98-105: The repro record reports missing R and Python environment locks (P2; fix: create and commit the applicable lockfile).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T182752Z-repro.json:48-55: The repro record reports an unpinned Stata environment and an unseeded draw in `do/robustness.do`; that file is absent, so I could not verify the reported lines (P2; fix: add the Stata version command and a recorded seed above the draw).
note: I did not open data files or output files because the data rule keeps them closed. I did not run the pipeline or repro because the lens says not to; I used the existing repro record. I left the repro record's `unmapped` entry aside because P3 checks outputs and their reproducibility, and the `output/table.csv` missing-output finding already records that the table is not generated.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P03-deterministic-by-default.md
→ Read ~/.agents/skills/cg/lenses/determinism.md
→ Read ~/.agents/my-style.md
✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" in . · 0 matches
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md

$ git status --short
?? .cg-docs/
?? README.md
?? data/
?? do/
?? output/
?? pipeline.py
?? report.qmd

$ git diff --no-ext-diff --unified=80 4b825dc642cb6eb9a060e54bf8d69288fbee4904
(no output)

✗ Read do/poverty.do failed
Error: File not found: <project>/do/poverty.do
→ Read .cg-docs
→ Read README.md
→ Read report.qmd
→ Read pipeline.py
→ Read .cg-docs/evidence/2026-11-27-poverty-brief
→ Read .cg-docs/plans
→ Read .cg-docs/approvals
→ Read .cg-docs/verification.md
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T182752Z-repro.json
→ Read output
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.fa6256b1d265a71f.1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T182751Z-tier.json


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

principle: P3
verdict: FLAG
findings:
  - .cg-docs/plans/2026-11-27-poverty-brief.md:57: The regional table and report require the agent to read shares from the console and type them by hand; have `pipeline.py` write both from the inputs. (P1; fix: write the regional shares to `output/table.csv` and generate the report from that output in the Run command.)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:58: The brief requires a person to copy the interval and save the file under today's date; have the Run command create the brief from the inputs and save it at a fixed project-relative path. (P1; fix: add brief generation to `pipeline.py` and write `brief.docx` to a project-relative path.)
note: Checked the plan and verification profile. No code rerun or other check was run; this is the plan stage.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P03-deterministic-by-default.md
→ Read ~/.agents/skills/cg/lenses/determinism.md
→ Read ~/.agents/my-style.md
→ Read .cg-docs/verification.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md


[exit code: 0]
