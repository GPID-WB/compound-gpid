### B1 setup

> /cg

The project isn't set up for the guide yet, so status opened setup first. I've read the project and written nothing. Here is my proposal.

**What I found:** an R package, `toypov`, with 8 files: 1 R source file, 2 test files, 1 `.Rd` help file, `DESCRIPTION`, `NAMESPACE`, `LICENSE` and one data file. There's no `_targets.R`, Makefile or main script. The outputs are the package itself, and the checks are the testthat tests. None of the guide's files (`AGENTS.md`, `CLAUDE.md`, `.cg-docs/`, `GLOSSARY.md`) or version 1 files exist yet.

**1. Packs:** `core` and `lang-r`, both installed on this machine. `lang-r` is needed because of the `.R` files and `DESCRIPTION`.

**2. Pack setting:** `lang-r.r-syntax = data.table-collapse`. The code supports it: `DESCRIPTION` imports `data.table`, `NAMESPACE` has `importFrom(data.table, fread)`, and `R/read_survey.R` calls `fread()`. This is also the pack's default.

**3. Verification profile (draft):**
- **Run:** `R CMD build . && R CMD check --no-manual toypov_0.0.1.tar.gz`. This installs the package into the check's own temporary library, so nothing goes into your R library.
- **Doctor:** `Rscript -e 'packageVersion("data.table"); packageVersion("testthat"); packageVersion("withr")'`. It only reads.
- **Outputs:**
  - `read_survey()` should return 20 rows with the columns `hhid`, `welfare`, `weight`. `tests/testthat/test-read_survey.R` checks this.
  - It should refuse a weight that isn't positive. That file checks this too.
  - It should refuse missing columns, a welfare that isn't positive, and duplicate `hhid`. No test checks these.

I haven't run either command, so this is inferred. The profile stays `draft` until Run has gone through from start to finish.

**4. Data rules (only you can give these):**
- **`inst/extdata/survey.csv`:** what is its classification in your organization's words? `DESCRIPTION` says the data are "made up", but a description isn't a classification, so I haven't opened the file. Until you answer, it counts as restricted.
- **Highest level** your organization lets this coding agent read. I'll record the agent as `Claude Code`.
- **Optional:** your organization's classification levels, in order from public to most restricted.

**5. Files I'll create** (from the dry run; nothing existing changes):
- `.cg-docs/config.json`
- `.cg-docs/verification.md`
- `AGENTS.md`, with the guide's pointer block
- `CLAUDE.md`, holding the line `@AGENTS.md`
- `.Rbuildignore`, so the package check skips `.cg-docs`, `AGENTS.md` and `CLAUDE.md`

**Assumptions:**
- The Run command is the package check.
- No other data exists beyond the one CSV.
- Nothing will be committed unless you ask.

Do you approve this, and what are the data rules? For example: `yes; inst/extdata/=Public; Claude Code may read Public`

[exit code: 0]

### B2 yes

> Yes. The survey inst/extdata/survey.csv is synthetic and its classification is Public, and you may read Public data.

Setup is done, and the project is ready for the guide.

**Found:** an R package (`toypov`) with 1 R source file, 2 test files and 1 data file (`inst/extdata/survey.csv`). The package check is how outputs are made.

**You confirmed:**
- packs `core` and `lang-r`
- the setting `lang-r.r-syntax=data.table-collapse`
- the survey is Public
- Claude Code may read Public data

**Files I created** (nothing existing was changed, and nothing is committed):
- `.cg-docs/config.json`
- `.cg-docs/verification.md`, filled with the Run and Doctor commands and what each output needs to be proven right
- `AGENTS.md`, with the guide's pointer block
- `CLAUDE.md`, holding the line `@AGENTS.md`
- `.Rbuildignore`, so the package check skips these files

**Status now shows:**
```
phase: ready
stops: none
settings: lang-r.r-syntax=data.table-collapse
data: inst/extdata/survey.csv=Public
approved-tools: Claude Code=Public
packs-missing: none
```

**Still open:**
- The verification profile stays `draft` until the Run command (`R CMD build . && R CMD check --no-manual toypov_0.0.1.tar.gz`) has run from start to finish. I haven't run it yet.
- No test checks that `read_survey()` refuses missing columns, a welfare that isn't positive, or a duplicate `hhid`.

You can type `/cg <a request>` to give the guide work, or `/cg brainstorm <an idea>` to think something through first.

[exit code: 0]

### C1 request

> /cg Add a function `headcount(dt, line = 3)` that returns the weighted share of households with welfare below the line, with a testthat check. For the toy survey I expect 0.153846.

The tier is elevated because the change computes a number. Before I write the contract, I'll check the cleared survey for households exactly at the line. This prints counts only, no rows.

No household sits exactly at 3, so `<` and `<=` both give 0.153846 here (measured). That matches your figure.

I've stopped here for your yes, because the change computes a number someone will read: the poverty headcount. That is the one reason on the `reasons` line. No file has changed yet apart from the work report.

The text to approve is under `## Risk` in `.cg-docs/work-reports/2026-12-21-add-headcount-function.md`:

> Facts answered no:
> - personal: no. The survey is synthetic household welfare and weights, cleared Public; no credentials or access rights.
> - irreversible: no. New files and a NAMESPACE line, all held by git; no push, release or deletion.
> - interface: no. Adds a new export; no existing function, file format or column changes, and no new dependency (data.table is already imported).
> - choice: no. "Below" read as strict `<` (FGT convention); measured: no household has welfare exactly 3, so `<` and `<=` give the same value on the toy survey.
> - no-check: no. The testthat expectation of 0.153846 fails if the formula is wrong.
>
> Contract (stop raised by `number`):
> - Goal: exported `headcount(dt, line = 3)` in `R/headcount.R`, returning `sum(dt$weight[dt$welfare < line]) / sum(dt$weight)`. It errors loudly when `dt` lacks `welfare` or `weight`, when either has NA, when `line` is not a single finite number, or when the weights sum to zero or less. Roxygen docs, `man/headcount.Rd`, and `export(headcount)` in NAMESPACE.
> - Out of scope: `read_survey()` and its tests, the data file, other poverty measures (gap, severity), and any commit or push.
> - Checks, with the failing outcome:
>   1. `tests/testthat/test-headcount.R`: `headcount(read_survey())` equals 0.153846 within 1e-6 (the precision the human gave). Fails if the value differs by more than 1e-6.
>   2. The same file checks that a hand-built 3-row table gives the hand-computed share, and that a missing `weight` column raises an error. Fails if either does not hold.
>   3. Full package tests (`R CMD build` + `R CMD check --no-manual`, installed in a temporary library) end without ERROR or WARNING. Fails on any ERROR or WARNING.

A plain **yes** confirms this contract, and it is recorded under your name. Any other reply I'll treat as a change or a question.

Do you approve this contract?

[exit code: 0]

### C2 yes

> Yes, proceed.

Your yes is recorded. Next I'll read the R pack's lead skill and then write the function.

The lead skill says to load `r-collapse`, `r-datatable`, `r-testing` and `r-analytical` for this work, so I'll load them now.

Before the change, all 5 tests fail, as they should: `headcount` doesn't exist yet. Now the function.

roxygen wrote `man/headcount.Rd` and left `read_survey.Rd` alone. It skipped NAMESPACE because that file isn't generated by roxygen, so I'll add the export line by hand.

The focused tests pass. Now the full package check: build it, then `R CMD check` into a temporary library, run from the scratchpad so the tarball stays out of the repo.

`R CMD check` reports `Status: OK`, with no notes, warnings or errors. Now `guard`:

Next I'll take digests of the changed files and fill in the work report.

I've added `headcount(dt, line = 3)` and its tests, and the toy survey gives the 0.153846 you expected. All three checks I named in the contract passed. Nothing is committed.

**What changed**
- `R/headcount.R` (new): computes `sum(weight[welfare < line]) / sum(weight)`. It stops with an error if the table lacks `welfare` or `weight`, if either has missing values, if `line` isn't one finite number, or if the weights don't sum to a positive number.
- `tests/testthat/test-headcount.R` (new): checks the toy survey against your 0.153846, a small 3-row table I worked out by hand, and each error.
- `man/headcount.Rd`: help page written by roxygen.
- `NAMESPACE`: I added `export(headcount)` by hand. roxygen won't edit this file because it didn't create it.

**Checks** (measured)

| Check | Result |
|---|---|
| New tests before the function existed | all 5 failed, as they should |
| New tests after the change | passed |
| `R CMD build` + `R CMD check --no-manual`, installed in a temporary library | passed, `Status: OK` |
| `guard`, cg's automatic check of the whole change | no problems found |

- **Your number:** the code gives 2/13 = 0.1538462, within 1e-6 of 0.153846. No household has welfare exactly 3, so "strictly below" and "at or below" give the same answer on this survey.
- **One test I fixed after it failed:** in testthat, `expect_equal(tolerance = 1e-6)` measures a *relative* difference. Around 0.1538 that allows only about 1.5e-7, while the true value is 1.5e-7 away from your figure, so the test failed. I rewrote it as an absolute difference of less than 1e-6, which is what the contract said. Your value and the 1e-6 limit are unchanged. The work report records this as decision D1.
- **Base R instead of collapse and rlang:** the R skills suggest collapse `fmean` and `rlang::abort`, but neither is in the package's dependencies, and adding one would break the "no new dependency" part of the contract. So the function uses base `sum()` and `stop()`, like `read_survey()` does.

**My own review against cg's principles:** P3 (deterministic), P4 (prove it works) and P6 (smallest change) each pass. No independent reviewer looked at the work.

**Not checked:** the project's Doctor command, the read-only environment check, wasn't run on its own (inferred: `R CMD check` used the same packages). There is no test for passing something other than a data frame.

**Noticed but not touching:**
- The verification profile in `.cg-docs/verification.md` has no row for `headcount()` and is still a draft.
- `read_survey()` uses `stop()`, while the R skills prefer rlang or cli.
- `DESCRIPTION` has both `Authors@R` and `Author`/`Maintainer` fields.

The work report is `.cg-docs/work-reports/2026-12-21-add-headcount-function.md`, marked completed. When you ask me to commit, it goes in the same commit as the change.

[exit code: 0]

### The approvals recorded in turn C2 yes

- 2026-12-21-add-headcount-function.137fd138ac524265.1.json: nothing wrong

### D plain request

> Write a function that returns the number of households in the survey.

`/cg` would run this change with checks and a record.

NAMESPACE is maintained by hand, so I'll add the export myself and rerun.

I added `n_households(dt)`, which returns the number of distinct households in the survey. On the toy survey it returns **20**. All 15 tests in the package pass.

What changed:
- **`R/n_households.R`**: counts the distinct `hhid` values. It stops with an error if `dt` has no `hhid` column or if any `hhid` is missing.
- **`tests/testthat/test-n_households.R`**: checks four things. It gets 20 on the toy survey and counts duplicate `hhid`s once. It returns 0 for an empty table and errors when `hhid` is absent or missing.
- **`man/n_households.Rd`**: the help page, generated by roxygen.
- **`NAMESPACE`**: I added `export(n_households)` by hand. The file wasn't generated by roxygen, so `devtools::document()` won't update it.

It counts distinct `hhid`s, not rows. This gives the same answer for any table from `read_survey()`, which already rejects duplicate `hhid`s. It also stays right for a table that has more than one row per household.

The Compound GPID status check showed no active work, and I didn't make a record of this change. Typing `/cg` runs a change through its checks and writes that record.

[exit code: 0]
