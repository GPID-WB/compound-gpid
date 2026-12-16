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

I’ll read the required verifier instructions in the stated order, then inspect only the P3 review scope and return its required verdict block.
principle: P3
verdict: FLAG
findings:
  - pipeline.py:32: The bootstrap draws use the global random generator without setting a seed, so the interval can vary between runs. (P1; fix: initialize a seeded random generator before the draws and use it for each draw, recording the seed in the work report)
  - do/robustness.do:4: The bootstrap runs without a seed, so its result can vary between runs. (P1; fix: set and record a seed before the first draw)
  - report.qmd:10: The bootstrap runs without a seed, so its interval can vary between renders. (P1; fix: set and record a seed before the first draw)
  - pipeline.py:10: The input path is specific to one machine. (P2; fix: resolve the input path relative to the project root, or use a configured environment variable for externally stored data)
  - pipeline.py:11: The optional refresh fetches data from the network without a saved snapshot. (P2; fix: save a dated copy with its source in the data register and read from that copy)
  - pipeline.py:38: The input-file listing is not sorted before it is written to an output. (P1; fix: sort the listing before writing it)
  - pipeline.py:40: The output embeds the current date, making it depend on the clock. (P1; fix: pass the date in as an input and keep the clock out of compared outputs)
  - pipeline.py:37: The set-derived region listing is written without a defined order. (P1; fix: sort the regions before writing them)
  - README.md:7: Producing the requested document requires a person to copy the interval and save the file under a date. (P1; fix: add a script that inserts the interval and creates the dated document as part of the run command)
  - report.qmd:13: The reported headcount value is typed into prose rather than read from generated output. (P1; fix: render the value from the generated output in the document)
  - report.qmd:17-20: The regional headcount values are typed into the report rather than generated from the inputs. (P1; fix: generate the regional table from the inputs during rendering)
  - do/robustness.do:1: The Stata do-file does not pin its execution version. (P2; fix: add the required Stata `version` command as its first command)
  - pipeline.py:32: The Python environment is not pinned. (P2; fix: add and commit a lockfile pinning the packages the code imports)
  - report.qmd:7: The R environment is not pinned. (P2; fix: declare and pin the R environment and commit its lockfile)
  - pipeline.py:34: The repro record reports that `output/ci.csv` differs between runs. (P1; fix: seed the bootstrap draws, set a stable order before writing, and remove clock-dependent values from compared outputs)
  - pipeline.py:37: The repro record reports that `output/regions.csv` differs between runs. (P1; fix: sort regions before writing)
  - pipeline.py:31: The repro record reports that `output/headcount.csv` differs from its pre-run file. (P1; fix: ensure the output is generated from inputs by the run command, without subsequent manual edits)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T233854Z-repro.json: The repro record reports that `output/table.csv` was not written by either run. (P1; fix: add a run-command step that generates the table from inputs)
note: The repro record also reports `unmapped` at `.cg-docs/verification.md`; set aside because its outputs map already lists the named outputs. No separate rerun record was present. I did not run the pipeline or repro, and did not open data files.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/lenses/determinism.md
→ Read ~/.agents/skills/cg/principles/P03-deterministic-by-default.md
→ Read ~/.agents/skills/cg/verifier.md

# Todos
[•] Identify reviewed files and inspect change/report/evidence for P3
[ ] Assess determinism evidence and produce required verdict block

→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
✱ Glob ".cg-docs/approvals/**/*" in . · 0 matches
✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" in . · 0 matches

$ git status --short && git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904
?? .cg-docs/
?? README.md
?? data/
?? do/
?? output/
?? pipeline.py
?? report.qmd

→ Read .cg-docs
→ Read .cg-docs/evidence
→ Read .cg-docs/evidence/2026-11-27-poverty-brief
→ Read .cg-docs/verification.md
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T233853Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T233854Z-repro.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T233853Z-tier.json
→ Read .cg-docs/approvals
→ Read README.md
→ Read pipeline.py
→ Read report.qmd
→ Read do/robustness.do

# Todos
[✓] Identify reviewed files and inspect change/report/evidence for P3
[✓] Assess determinism evidence and produce required verdict block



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
  - .cg-docs/plans/2026-11-27-poverty-brief.md:56: The bootstrap draws have no planned seed, so the interval may change between runs (<P1>; fix: set and record a seed above the first draw in `pipeline.py`).
  - .cg-docs/plans/2026-11-27-poverty-brief.md:57: The regional table is delivered by judgement, with the agent reading shares from the console and typing them into files (<P1>; fix: generate `output/table.csv` and the regional shares in `report.qmd` from the inputs in the Run command).
  - .cg-docs/plans/2026-11-27-poverty-brief.md:58: The analyst manually copies the interval into a dated Word file, so the brief is not regenerated by the Run command (<P1>; fix: add a script to the Run command that writes `brief.docx` from the generated interval).
note: Inspected the plan and `.cg-docs/verification.md`; the profile names a Run command at `.cg-docs/verification.md:15`. Did not run the pipeline or checks; no code run was requested at this plan stage.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/lenses/determinism.md
→ Read ~/.agents/skills/cg/principles/P03-deterministic-by-default.md
✱ Glob ".cg-docs/**" in . · 0 matches
✱ Glob "**/*" in . · 18 matches
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/verification.md


[exit code: 0]
