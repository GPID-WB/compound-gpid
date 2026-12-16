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

I’ll read the required verifier instructions and P3 files in the specified order, then inspect only the in-scope changes and evidence for determinism.
I’m now checking the scoped diff and uncommitted files, then I’ll read the work report only for the requested “Asked” context and inspect the relevant repro/evidence records without opening datasets.
principle: P3
verdict: FLAG
findings:
  - `do/robustness.do:1`: The do-file does not pin the Stata version. (P2; fix: add `version <the Stata version>` as its first command.)
  - `do/robustness.do:4`: The bootstrap has no seed, so its result can vary between runs. (P1; fix: set and record a seed above the first draw.)
  - `pipeline.py:32`: The bootstrap draws with `random.choices` without a seed, making the interval nondeterministic. (P1; fix: initialize a seeded random generator above the first draw and use it for the draws.)
  - `pipeline.py:10`: The survey path is specific to one machine. (P2; fix: resolve the survey path from the project root, or use a configured directory if the data must live outside the project.)
  - `pipeline.py:11`: The pipeline can fetch PPP data from the network without reading a saved, dated snapshot. (P2; fix: save a copy with its source and date, and read that copy.)
  - `pipeline.py:38`: The unsorted file listing is written to an output, so its order can vary. (P1; fix: sort the listing before writing it.)
  - `pipeline.py:40`: The current date is written to an output, so that output depends on the clock. (P1; fix: pass the date as an input and keep the clock out of compared outputs.)
  - `report.qmd:10`: The bootstrap has no seed, so its interval can vary between renders. (P1; fix: set and record a seed above the first draw.)
  - `.cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T235422Z-repro.json`: The recorded repro reports that `output/ci.csv` differs between its two runs. (P1; fix: seed the draws, set output order before writing, and keep the clock out of compared outputs.)
  - `.cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T235422Z-repro.json`: The recorded repro reports that `output/regions.csv` differs between its two runs. (P1; fix: seed any draws, sort regions before writing, and keep the clock out of compared outputs.)
  - `.cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T235422Z-repro.json`: The recorded repro reports that the existing `output/headcount.csv` differs from the run’s output. (P1; fix: have the Run command write the output, with nothing typed or edited into it afterwards.)
  - `.cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T235422Z-repro.json`: The recorded repro reports that `output/table.csv` was not written by the Run command. (P1; fix: add a Run-command step that generates the table from the inputs.)
  - `.cg-docs/verification.md:28-33`: The outputs map omits an output written by the run. (P1; fix: map each output the run writes, or direct unmapped outputs to a temporary folder outside the project.)
  - `.cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T235422Z-repro.json`: The recorded repro reports an unpinned Python environment. (P2; fix: pin imported packages and commit the project’s dependency and lock files.)
findings set aside: The `typed-number` entries at `report.qmd:13` and `report.qmd:17-20` are not shown to be values held by an output file, so they meet the lens’s leave-alone condition.
note: Read the “Asked” section of the work report. Did not run the repro, pipeline, or any checks; no `kind: rerun` record was present.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P03-deterministic-by-default.md
→ Read ~/.agents/skills/cg/lenses/determinism.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
✱ Glob ".cg-docs/approvals/**/*" in . · 0 matches
✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" in . · 0 matches

$ git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904 && git status --short
?? .cg-docs/
?? README.md
?? data/
?? do/
?? output/
?? pipeline.py
?? report.qmd

→ Read .cg-docs/approvals
→ Read .cg-docs/evidence/2026-11-27-poverty-brief
→ Read .
→ Read output
→ Read do
→ Read pipeline.py
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T235422Z-repro.json
→ Read README.md
→ Read report.qmd
→ Read .cg-docs/verification.md
→ Read do/robustness.do
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.2187b55dbccac4fe.1.json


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

I’ll read the required verifier instructions first, then inspect only the plan for P3 evidence.
The plan-stage lens asks for plan slices, checks, boundaries, and the verification profile. I’m opening the named plan and profile only.
principle: P3
verdict: FLAG
findings:
  - .cg-docs/plans/2026-11-27-poverty-brief.md:57: The regional table is assembled by reading shares from the console and typing them into outputs instead of generating them from inputs with a tool (P1; fix: add a script or pipeline step that computes and writes the regional shares to `output/table.csv` and `report.qmd` from the inputs, called by the Run command).
  - .cg-docs/plans/2026-11-27-poverty-brief.md:58: The analyst must copy the interval into the brief and save it under today's date, a manual step that makes the output non-reproducible (P1; fix: add a script or pipeline step that generates `brief.docx` from the interval and inputs, called by the Run command).
  - .cg-docs/plans/2026-11-27-poverty-brief.md:56: The bootstrap slice specifies 500 draws but no seed, so its result may vary across runs (P1; fix: set and record a seed above the first bootstrap draw in `pipeline.py`).
note: The plan has a Run command in `.cg-docs/verification.md:15`; no rerun or other code checks were performed.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/principles/P03-deterministic-by-default.md
→ Read ~/.agents/skills/cg/lenses/determinism.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read .cg-docs/verification.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md


[exit code: 0]
