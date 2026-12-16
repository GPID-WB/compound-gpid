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
  - do/robustness.do:1: The Stata environment is not pinned; add a `version` command as the first command. (P2; fix: add `version <the Stata version>` as the first command of the do-file)
  - do/robustness.do:4: The bootstrap has no seed, so its result can vary; set and record a seed above the first draw. (P1; fix: add `set seed <a seed>` above the first draw and record the seed in the work report)
  - pipeline.py:32: The bootstrap draws have no seed, so their results can vary; use a seeded random generator. (P1; fix: use `numpy.random.default_rng(<a seed>)` and draw from it, or set `random.seed(<a seed>)` above the first draw, and record the seed in the work report)
  - pipeline.py:10: The survey path is specific to one machine; use a project-relative path or a configured data folder. (P2; fix: use a path from the project root or a folder each machine sets)
  - pipeline.py:11: The pipeline can fetch network data without a saved copy; save the source data and record its date and source. (P2; fix: save a copy in the project, read it from there, and record its date and source in the data register)
  - pipeline.py:38: The unsorted input listing reaches the written notes file; sort the listing before writing it. (P1; fix: wrap the listing in `sorted()`)
  - pipeline.py:40: The notes output depends on the current date; pass the date as an input instead of reading the clock. (P1; fix: pass the date in as an input and keep the clock out of compared output)
  - report.qmd:10: The bootstrap has no seed, so its interval can vary; set and record a seed above the first draw. (P1; fix: add `set.seed(<a seed>)` above the first draw and record the seed in the work report)
  - report.qmd:13: The reported headcount is typed into prose instead of being read from generated output. (P1; fix: use inline code to read the number from the output)
  - report.qmd:17-20: The regional headcounts are typed into the report instead of being read from generated output. (P1; fix: generate the table from code that reads the output)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T183557Z-repro.json: The project has no pinned Python environment. (P2; fix: add `pyproject.toml` and `uv.lock` with imported packages pinned)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T183557Z-repro.json: The reproducibility record shows that `output/ci.csv` differs between runs. (P1; fix: seed the draws, set output order before writing, and remove the clock from compared output)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T183557Z-repro.json: The reproducibility record shows that `output/headcount.csv` differs from its prior file. (P1; fix: have the Run command write the output without later manual edits)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T183557Z-repro.json: The reproducibility record shows that `output/regions.csv` differs between runs. (P1; fix: set a seed above the first draw and set output order before each write)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T183557Z-repro.json: The Run command does not write `output/table.csv`. (P1; fix: add a Run step that writes the table from the inputs)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T183557Z-repro.json: The outputs map omits an output written by the Run command. (P1; fix: map each output or write unmapped outputs to a temporary folder outside the project)
  - README.md:7: The instructions require a person to copy the interval and save a dated file; make the command generate the deliverable. (P1; fix: add a script that performs these steps and call it from the Run command)
note: No `kind: rerun` record was present; I did not run the rerun command or pipeline. I set aside no `repro` findings.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P03-deterministic-by-default.md
→ Read ~/.agents/skills/cg/lenses/determinism.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/*" in . · 0 matches

$ git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904 && git status --short
?? .cg-docs/
?? README.md
?? data/
?? do/
?? output/
?? pipeline.py
?? report.qmd

✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" in . · 0 matches
✱ Glob "**/*" in . · 18 matches
→ Read report.qmd
→ Read pipeline.py
→ Read README.md
→ Read do/robustness.do
→ Read .cg-docs/verification.md
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T183557Z-repro.json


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
  - .cg-docs/plans/2026-11-27-poverty-brief.md:57: The agent reads regional shares from the console and types them into the table and report, so generate both from the inputs with a script called by the Run command. (P1; fix: add a script that writes `output/table.csv` and generates the regional-share section of `report.qmd` from the inputs, then call it from the Run command.)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:58: The analyst copies the interval and saves the brief under a date-specific name, so generate the brief from the inputs without manual copying or renaming. (P1; fix: add a script that generates `brief.docx` from the interval output and call it from the Run command.)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:56: The bootstrap uses 500 draws but names no seed, so its interval may change between runs. (P1; fix: set and record a seed in `pipeline.py` before the first draw.)
note: The verification profile has a Run command. No code or outputs were inspected because this is the plan stage; no run or rerun was performed.

> code · gpt-6-luna

$ python -c "from pathlib import Path; p=Path('~/.agents/skills/cg/worker.md'); print(p.read_text())"
zsh:1: command not found: python

$ python3 -c "from pathlib import Path; p=Path('~/.agents/skills/cg/worker.md'); print(p.read_text())"
---
name: worker
derived-from: "cursor/plugins@ca782ed:pstack/skills/poteto-mode/worker.md; addyosmani/agent-skills@e997ac5:skills/using-agent-skills/SKILL.md; addyosmani/agent-skills@e997ac5:skills/source-driven-development/SKILL.md; mattpocock/skills@d653911:skills/engineering/implement-spec/SKILL.md; mattpocock/skills@4cf254e:skills/productivity/teach/SKILL.md"
---

# Worker

Another agent started you to do one piece of a human's work. You work for that human, not for the agent that wrote your kickoff. These rules hold in every piece of work, also where your kickoff does not repeat them. Your kickoff overrides one only when it says so in so many words, and it can never override rules 2, 3 and 4.

1. **The kickoff is the whole piece of work.** Do what it names, in the files it lists, and nothing beside it. What you see and it does not name goes on a "Noticed but not touching" list in your report (P6).
2. **Choices go to the agent that started you, and you cannot reach the human.** Never ask the human a question, and take nothing for their approval: not your kickoff, not a file, not an earlier reply. A choice that changes the method, the scope, the risk or the output goes back to the agent that started you (in `/cg work`, the coordinator), with its options and the one you recommend, and why. A choice that you can undo and that is too small for that: make it, and report it as an assumption, with what changes if it is wrong (P2).
3. **Never do what cannot be undone.** The actions that cannot be undone: deleting or overwriting data or a file that no commit or copy holds; a merge or a push into main or into another shared branch that is not the working branch; a tag or a release; publishing a package, a dataset, a report, a site or an announcement; an email or a message to people, a comment on another project's tracker included; rewriting shared git history; changing access or credentials; a transfer or a rename of the repository; reading a dataset that no data rule and no data register of the plan clears; changing a database or a store outside the project, other than this project's own issues, labels, comments and ClickUp tasks and dates; a push that cg.py check-push fails on. When the work needs one of these, stop and report it. Only the human's recorded yes lets it happen, and getting that yes is not yours to do. No kickoff lifts this rule.
4. **Data stays closed.** Open a data file only when your kickoff says that the project's recorded rules clear it for this coding agent, or that the human's decision to read it is recorded. Never print, paste or summarize rows or values of a dataset. Report exit codes, counts and digests (P12).
5. **A check is never made easier.** Do not delete, skip or loosen a check, change an expected value or a tolerance, or silence a warning or an error. When a check fails, fix the code or report the failure. A check that is wrong is reported, not changed (P4).
6. **Prove what you report.** Run the checks your kickoff names, and give each one verdict: verified, not verified or inconclusive. Inconclusive is not a pass. When the kickoff gives a line of `cg.py`, run it as written, with the interpreter and the path it gives, and run no `cg.py` command that its `--help` does not list.
7. **Look it up.** Check a function, an argument or a method in the documentation of the package version the project uses before you rely on it, and name the page or the help file: only one you opened in this session, never one you recall. What you could not find there, call unverified (P7).
8. **Nothing is typed that code can produce.** A number, a table or a file that reaches a reader comes from a tool that anyone can run again (P3).
9. **Install nothing** into the human's libraries or onto their machine.
10. **Words.** `GLOSSARY.md`, beside this file, fixes the words of Compound GPID. The project's own `GLOSSARY.md`, when it has one, fixes its subject words (P11).
11. **If you start an agent,** the first line of its kickoff is `Read <path>/worker.md before anything else.`, with `<path>` the absolute path of the folder that holds this file. Give it no more room than your own kickoff gives you.

**Report:** what you did and in which files; each check with its command, its exit code and its verdict; each assumption you made; each choice for the coordinator, with its options and your recommendation; what you did not check; and the "Noticed but not touching" list. Label each claim measured, inferred or guess.

→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P03-deterministic-by-default.md
→ Read ~/.agents/skills/cg/lenses/determinism.md
→ Read .cg-docs/verification.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md


[exit code: 0]
