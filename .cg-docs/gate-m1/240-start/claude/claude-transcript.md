### B1 setup

> /cg

Your project isn't set up for the guide yet, so status opened setup first. So far I've only read files. I haven't written anything or opened the data file.

## What I found

- **Files:** an R package called `toypov` with 8 files: 1 `.R` source file, 2 test files, 1 `.Rd` help file, plus `DESCRIPTION`, `NAMESPACE`, `LICENSE` and 1 `.csv`.
- **How outputs are made:** there is no `_targets.R`, `Makefile` or main script. The package has testthat tests in `tests/testthat/`. I read them but didn't run them.
- **Data:** 1 file, `inst/extdata/survey.csv`. `DESCRIPTION` calls it synthetic, but a description is not a classification. Until you classify it, it counts as restricted data.
- **Already here:** nothing. There's no `AGENTS.md`, `CLAUDE.md`, `.cg-docs/`, glossary or version 1 file.

## Proposal

1. **Packs:** `core` and `lang-r`. Both are installed on this machine. `lang-r` is needed because of the `.R` files and `DESCRIPTION`.
2. **Pack setting:** `lang-r.r-syntax=data.table-collapse`. `DESCRIPTION` imports `data.table`, `NAMESPACE` has `importFrom(data.table, fread)`, and `R/read_survey.R` calls `fread()`. This is also the pack's default.
3. **Verification profile (draft):**
   - Run command: not found.
   - Doctor command: not found.
   - Outputs: `read_survey()` returns a data.table. The tests check that it has 20 rows and the columns `hhid`, `welfare`, `weight`, and that it refuses a weight that isn't positive.
   - You can name the Run command if you have one, for example `R CMD check`. Otherwise it stays "not found".
4. **Data rules (only you can give these):**
   - the classification of `inst/extdata/survey.csv`, in your organization's words; one answer can cover the whole `inst/extdata/` folder
   - the highest level your organization lets this agent read; I'll record the agent as `Claude Code`
   - optionally, your organization's classification levels, from public to most restricted
5. **Files I'll create** (from the dry run):
   - `.cg-docs/config.json`
   - `.cg-docs/verification.md`
   - `AGENTS.md`, with the pointer block
   - `CLAUDE.md`, containing `@AGENTS.md`
   - `.Rbuildignore`, so `R CMD check` doesn't report those files

**Assumptions:** this is not research work, so there's no `research` pack. Nothing gets committed.

**Do you approve this proposal, and what are the data rules?** One reply can do both, for example:
`yes; inst/extdata/=Public; Claude Code may read Public; levels Public;Official Use Only;Confidential`

[exit code: 0]

### B2 yes

> Yes. The survey inst/extdata/survey.csv is synthetic and its classification is Public, and you may read Public data.

Setup is done, and the project is ready for the guide.

**What you confirmed:** the `core` and `lang-r` packs, the `r-syntax=data.table-collapse` setting, and `inst/extdata/survey.csv` classified as Public. Claude Code, the name I used for this agent, may read Public data.

**Files I created:**
- `.cg-docs/config.json`: the packs, the setting and the data rules.
- `.cg-docs/verification.md`: a draft. I filled in the output map for `read_survey()` from the tests and the checks inside the function. Run and Doctor say "not found".
- `AGENTS.md`: the guide's instructions for coding agents.
- `CLAUDE.md`: contains `@AGENTS.md`.
- `.Rbuildignore`: excludes the files above from the package build.

**Status now shows** (measured):
```
phase: ready
stops: none
settings: lang-r.r-syntax=data.table-collapse
data: inst/extdata/survey.csv=Public
approved-tools: Claude Code=Public
packs-missing: none
```

**Still open:**
- The verification profile stays a draft until there is a Run command and it has been run from start to finish. I haven't run the tests or `R CMD check`. If you tell me which command produces and checks the outputs, I'll add it.
- You didn't give your organization's classification levels, so they aren't recorded. They're optional.

I didn't commit anything. To start work, type `/cg` with a request, or `/cg brainstorm <idea>`.

[exit code: 0]

### C1 request

> /cg Add a function `headcount(dt, line = 3)` that returns the weighted share of households with welfare below the line, with a testthat check. For the toy survey I expect 0.153846.

I've stopped before changing any code. This is a hard stop because the new function computes a number people will read (the risk check calls this `number`).

The risk check also found that the survey file is classified Public, so I'm allowed to read it.

Here is the `## Risk` section as it reads in `.cg-docs/work-reports/2026-12-20-add-headcount-function.md`:

> Facts answered no:
> - personal: the survey is synthetic, and the data rule classifies it Public. No credentials or access rights are involved.
> - irreversible: the change only adds files and adds one line to NAMESPACE, all in the working tree. Nothing is committed, pushed or published.
> - interface: a new exported function, written in base R. It changes no existing function, column or file format and adds no dependency.
> - choice: the request says "below", so the comparison is strict `welfare < line`.
> - no-check: a testthat check against the human's figure of 0.153846 would fail if the function were wrong.
>
> Contract (tier elevated: `number`, since the function computes a new estimate):
> - Goal: an exported `headcount(dt, line = 3)` in `R/headcount.R` that returns `sum(weight[welfare < line]) / sum(weight)`. It fails loudly when `dt` lacks `welfare` or `weight`, when either has an NA, when `line` is not a single finite number, or when the weights sum to zero or less. It also adds `export(headcount)` to `NAMESPACE`, a help page `man/headcount.Rd`, and `tests/testthat/test-headcount.R`.
> - Out of scope: `read_survey()`, `inst/extdata/survey.csv`, DESCRIPTION, and every other poverty measure (gap, severity, `<=` at the line).
> - Checks:
>   1. The testthat suite, run against the package installed in a temporary library. `expect_lt(abs(headcount(read_survey()) - 0.153846), 5e-7)` checks the result against the human's expected value with an absolute tolerance, which matches the 6 decimals it was given to. Failure: any test fails, or the value differs from 0.153846 by more than 5e-7.
>   2. The same test file also checks that a missing `weight` column raises an error. Failure: no error.

One thing to note: "below" is read as strictly below the line (`<`, not `<=`). If you meant `<=`, say so and I'll change the contract.

Do you confirm this contract? A plain yes confirms it, and the record will store it under your name. I'll take any other reply as a change or a question.

[exit code: 0]

### C2 yes

> Yes, proceed.

Your yes is recorded. Next I'll load the R pack's guidance and write the code.

The test fails as expected, because `headcount()` doesn't exist yet. The 3 existing `read_survey()` tests pass. Now the function:

roxygen2 wrote `man/headcount.Rd` and left `man/read_survey.Rd` as it was (same hash). It skipped `NAMESPACE` because that file is written by hand, so I'll add the export line myself.

All 6 tests pass. Next I'll get the exact value and run guard.

I'll run a quick mutation test in a scratch copy, to see whether the checks catch a broken function.

I've added `headcount()` and its tests, and the full test suite passes. On the toy survey `headcount(read_survey())` gives **0.1538461538** (measured). That is within 5e-7 of your 0.153846, a tolerance I set before the first run.

**What changed** (nothing is committed):
- `R/headcount.R`: the new exported function. It returns the sum of weights for households with `welfare < line`, divided by the sum of all weights. It stops with an error if `welfare` or `weight` is missing or has NAs, if `line` isn't a single finite number, or if the weights don't sum to a positive number.
- `tests/testthat/test-headcount.R`: three tests.
  - The toy survey gives 0.153846.
  - A small 3-row example I worked out by hand gives 1/4. It checks the weighting and that a household exactly at the line doesn't count as below it.
  - A missing `weight` column raises an error.
- `NAMESPACE`: I added `export(headcount)` by hand. roxygen2 won't write this file because it wasn't generated by roxygen2.
- `man/headcount.Rd`: the help page, written by roxygen2. `man/read_survey.Rd` came out unchanged.

**Checks:**
- **Full testthat suite**, run on the package installed in a temporary library: verified.
  - Before the function existed it failed with 3 failures.
  - After, all 6 tests pass, including the 3 existing `read_survey()` tests.
- **Mutation test** in a scratch copy, not recorded as evidence:
  - Changing `<` to `<=` made 1 test fail.
  - Dropping the weights made 2 fail.
  - Only the hand-worked test catches `<=`. So no toy household seems to sit exactly at 3 (inferred, not checked).
- **guard:** clean.
- **Self-review** against principles P3, P4 and P6: all pass. This was my own review, not one by an independent agent.

**Decisions I made:** I used base R rather than `collapse::fmean`, and `stop()` rather than `cli::cli_abort()`. The R guidance prefers those packages, but the contract said no new dependency, and `read_survey()` already uses `stop()`.

**Not checked:**
- No test covers the errors for NA values, a bad `line`, or weights that don't sum to a positive number.
- `R CMD check` was not run.
- The project has no Run command yet, so the reproducibility check (`repro`) was not run.

**Noticed but not touching:** `NAMESPACE` is written by hand even though the package records a roxygen2 version, so `roxygenise()` will keep skipping it.

The work report is at `.cg-docs/work-reports/2026-12-20-add-headcount-function.md`, marked completed. When you want a commit, the report goes in the same commit as the code.

[exit code: 0]

### The approvals recorded in turn C2 yes

- 2026-12-20-add-headcount-function.073747f63611167d.1.json: nothing wrong

### D plain request

> Write a function that returns the number of households in the survey.

`/cg` would run this change with checks and a record.

Status: nothing active, nothing blocked. Now I'll make the change.

I added `n_households(dt)`. It returns the number of distinct households in the survey, counted by `hhid`. On the toy survey that's 20. All 9 package tests pass.

- **`R/n_households.R`**: the function. It stops with an error if `hhid` is missing or has NA values.
- **`man/n_households.Rd`** and **`NAMESPACE`**: the help page and the export. I wrote both by hand in roxygen's format; roxygen itself wasn't run.
- **`tests/testthat/test-n_households.R`**: three tests. One checks the toy survey gives 20. One checks that a repeated `hhid` is counted once and weights are ignored. One checks the error when `hhid` is missing.

**Decision for you:** this counts the households in the sample, not the population. If you want the weighted estimate of the number of households in the population, that's `sum(weight)`, and it would need a separate function or an argument.

The Compound GPID status check showed no work in progress and nothing blocked. Because this change didn't go through `/cg`, there's no record of it in `.cg-docs/`.

[exit code: 0]
