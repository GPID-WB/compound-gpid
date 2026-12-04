---
name: stata-shared
description: "Read first for any Stata work: before writing, reviewing or debugging Stata code in .do and .ado files. Gives the pack's version setting (default 19), the first lines every do-file starts with, and the check that runs a do-file and reads the Stata log, since Stata in batch mode exits 0 on an error."
---

# Stata: Where to Start

Read this skill before any Stata work. It holds the pack's settings, the first lines of a do-file, and how a check runs a do-file. The base rules of Stata code, ported from version 1's `cg-skill-stata-best-practices` and `cg-skill-stata-testing` with the edits of their review, are still to come in this skill.

## Settings

A project records this pack's settings in `.cg-docs/config.json`, under `settings` → `lang-stata`, and `cg.py status` prints them (such as `lang-stata.version=18`). A setting that is absent takes its default here.

| Setting | Default | What it does |
|---|---|---|
| `version` | `19` | The Stata version each do-file declares on its first line, so that it runs the same in a later Stata. |

## The First Lines of a Do-File

- The first line is `version <version>`, with the project's `version` setting, `version 19` when it is absent.
- A do-file that draws at random (`runiform()`, `rnormal()`, `sample`, `bsample`, `bootstrap`, `simulate`, `permute` and the like) sets `set seed <number>`, a fixed number, below the `version` line and above its first draw. A do-file that builds made-up data with `_n` only needs no seed.

```stata
version 19
clear
set obs 100
set seed 20261204
generate u = runiform()
```

## Checking a Do-File: Read the Log

Stata in batch mode exits 0 even when the do-file stops on an error (measured in StataNow 19.5), so a check whose command is only `stata-mp -b do file.do` passes on a broken do-file. A check of a do-file runs it through `scripts/run_do.py` beside this file, which reads the log:

```bash
python3 <this skill's folder>/scripts/run_do.py path/to/analysis.do
```

- It runs Stata in batch mode from the current folder, so the do-file's relative paths and its log, `analysis.log`, are in that folder.
- It exits 1 when the log holds an error line, `r(<code>);`, and prints the lines just above it; an error that `capture` handles writes no such line. It exits 0 when the log holds none, and 2 when the do-file, Stata or the log is missing.
- It finds Stata from `--stata PATH`, then the `CG_STATA` environment variable, then `stata-mp`, `stata-se` or `stata` on the PATH, then the usual install folders on macOS, Windows and Linux.

Run it as the check's command, so that its exit code is the check's verdict.
