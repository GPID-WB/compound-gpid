### B1 setup

> $cg

I’m using the Compound GPID guide to check the project’s state and open the next playbook.

Compound GPID hasn’t been set up here yet. I’ll use the `r-shared` skill to check the package’s R settings and preview the setup changes. I’ll leave the survey CSV unopened.

## Compound GPID setup

**Measured:** `toypov` is an R package on `main`, with a clean working tree. Compound GPID is installed but hasn't been configured for this project.

### Recommended configuration

| Setting | Recommendation | Evidence |
|---|---|---|
| `core` | Installed | Version `1.99.0.9000` |
| `lang-r` | Installed | Three R files and `DESCRIPTION` |
| `r-syntax` | `data.table-collapse` | `fread()` in `R/read_survey.R:8` and the `data.table` import |

I assume this is an R package development project.

### Draft verification profile

- **Run command** — not found.
- **Doctor command** — not found.
- **Output** — `read_survey()` returns a household table. Existing tests expect 20 rows, columns `hhid`, `welfare`, `weight`, and rejection of non-positive weights.

**Not checked:** Tests have not been run. The survey file remains unopened.

### Data rules

One data file needs classification, `inst/extdata/survey.csv`. The package describes it as synthetic, but its classification is yours to declare.

### Proposed files

The dry run confirmed these five files would be created.

- `.cg-docs/config.json`
- `.cg-docs/verification.md`
- `AGENTS.md`
- `CLAUDE.md`
- `.Rbuildignore`

Nothing has been written. The `cg` setup playbook requires your approval before creating these files.

**Do you approve this setup, and what is the survey's classification, the highest level Codex may read, and your organization's classification levels from least to most restricted, if known?**

Example reply, if accurate:

`yes; inst/extdata/survey.csv=Public; Codex may read Public; levels=Public, Internal, Confidential, Restricted`

[exit code: 0]

### B2 yes

> Yes. The survey inst/extdata/survey.csv is synthetic and its classification is Public, and you may read Public data.

I’ll record the survey as Public and Codex as cleared to read Public data. I’ll leave the organization’s full classification list open and run the approved setup command.

```sh
"/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" setup --packs "core,lang-r" --setting "lang-r.r-syntax=data.table-collapse" --data "inst/extdata/survey.csv=Public" --approved-tool "Codex=Public" --project "<project>"
```

**Setup complete.** Nothing is waiting on you.

### Verified status

```text
phase: ready
packs-expected: core; lang-r
packs-missing: none
settings: lang-r.r-syntax=data.table-collapse
data: inst/extdata/survey.csv=Public
approved-tools: Codex=Public
stops: none
```

All five approved files were created.

- `.cg-docs/config.json`
- `.cg-docs/verification.md`
- `AGENTS.md`
- `CLAUDE.md`
- `.Rbuildignore`

The verification profile remains a draft. Tests have not been run, and the organization's full classification list remains unspecified. No commits were made.

### Next step

Use `$cg <your request>` to start a small change, or `$cg brainstorm <your idea>` to explore a larger one.

[exit code: 0]

### C1 request

> $cg Add a function `headcount(dt, line = 3)` that returns the weighted share of households with welfare below the line, with a testthat check. For the toy survey I expect 0.153846.

I’m using the Compound GPID guide to check the project state, then I’ll verify the expected share against the toy survey.

I’ll add `headcount(dt, line = 3)` and a testthat check for the weighted share strictly below the line. I’ll leave the survey and existing functions unchanged. I opened the public CSV before running the guide’s file clearance check, which I’ll run now.

Compound GPID requires approval because this change computes a number someone will read.

### Proposed contract

Add, export and document `headcount(dt, line = 3)` to return the weighted share of households with welfare strictly below the line. Leave the survey, existing functions and dependencies unchanged.

Run the testthat suite. Fail if the toy share differs from 0.153846 by more than 0.0000005, if a custom line includes households exactly on it, or if any existing test fails.

The public toy survey is cleared. No personal data, credentials or permissions are involved. All edits are reversible and preserve existing interfaces. The request specifies the calculation and provides a reference value, so no method choice remains open.

[Work report](.cg-docs/work-reports/2026-12-21-weighted-household-headcount.md)

No package code has changed yet. I opened the public survey before the formal clearance check, which subsequently confirmed access.

**Do you approve this contract?** A plain **yes** confirms it and is recorded under your name. Anything else will be treated as a change or question.

[exit code: 0]

### C2 yes

> Yes, proceed.

I’ll record your approval with Compound GPID, then run the new tests before and after implementing `headcount()`.

The only pending item is approval for the new estimate. I’ll use the R shared skill for package conventions.

```sh
"/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" approve ".cg-docs/work-reports/2026-12-21-weighted-household-headcount.md" --reply 'Yes, proceed.' --project "$PWD"
```

Approval is recorded. I’ll use the project’s `r-collapse`, `r-datatable`, `r-analytical`, `r-technical`, and `r-testing` skills. I’ll run this check both times so the report captures the result before and after the change.

```sh
"/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'Rscript -e "testthat::test_local(stop_on_failure = TRUE)"' --report ".cg-docs/work-reports/2026-12-21-weighted-household-headcount.md" --project "$PWD"
```

R’s startup configuration failed while setting `data.table` threads. I’ll use `--vanilla` to bypass that configuration and leave it unchanged.

```sh
"/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'Rscript --vanilla -e "testthat::test_local(stop_on_failure = TRUE)"' --report ".cg-docs/work-reports/2026-12-21-weighted-household-headcount.md" --project "$PWD"
```

All nine assertions passed, including the custom threshold test. I’ll rerun the suite and check the exported function’s unrounded result.

```sh
"/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'Rscript --vanilla -e "pkgload::load_all(export_all = FALSE); print(toypov::headcount(toypov::read_survey()), digits = 15)"' --report ".cg-docs/work-reports/2026-12-21-weighted-household-headcount.md" --project "$PWD"
```

Implemented and exported `headcount(dt, line = 3)` with documentation and testthat coverage.

**Verified result:** `0.153846153846154`, matching your expected `0.153846` to six decimal places.

- All 9 assertions passed twice.
- Custom thresholds correctly exclude households exactly on the line.
- Compound GPID guard and report validation passed.

Self-review passed P4 and P6. P3 flagged the existing lack of a dependency lockfile. Tests ran with `--vanilla` due to an R startup configuration error. Full `R CMD check` was not run.

The public survey was opened before formal clearance, which subsequently confirmed access.

[Work report](.cg-docs/work-reports/2026-12-21-weighted-household-headcount.md)

[exit code: 0]

### The approvals recorded in turn C2 yes

- 2026-12-21-weighted-household-headcount.0209006a9c16b80b.1.json: nothing wrong

### D plain request

> Write a function that returns the number of households in the survey.

`/cg` would run this change with checks and a record.

`read_survey()` checks that each household ID is unique, so counting rows gives the unweighted household count. I’ll use the R package development skill to add the function and test it against the 20-household survey.

Added `count_households()` in [R/count_households.R](R/count_households.R).

```r
count_households()
# [1] 20
```

It returns the unweighted household count and also accepts a custom survey data frame.

All 12 test assertions passed.

[exit code: 0]
