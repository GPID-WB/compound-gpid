### B1 setup

> $cg

I’m using the Compound GPID guide to check the project’s status and open the playbook it recommends.

The guide found that setup is pending. I’m using the `r-shared` skill to check the R package settings and reviewing the tests without opening the survey CSV.

## Compound GPID — Setup

**Status:** Setup required. The repository is clean on `main`. No files have been changed.

### Recommended configuration

| Pack | Installed | Setting |
|---|---|---|
| `core` | Yes | Default |
| `lang-r` | Yes | `r-syntax=data.table-collapse` |

The R setting matches the `data.table` dependency in `DESCRIPTION:12` and `fread()` in `R/read_survey.R:8`.

### Verification profile (draft)

| Item | Finding |
|---|---|
| Package | `toypov` |
| Run command | Not found |
| Doctor command | Not found |
| Output | `read_survey()` returns a household data table |
| Existing tests | Expect 20 rows, three named columns and rejection of non-positive weights |

Tests have not been run.

### Data rules

One data file was found, `inst/extdata/survey.csv`. The package describes it as synthetic. I have not opened it. Its classification remains unknown.

### Files to create

The dry run confirmed these five files.

- `.cg-docs/config.json`
- `.cg-docs/verification.md`
- `AGENTS.md`
- `CLAUDE.md`
- `.Rbuildignore`

**Do you approve this setup, and what classification applies to the CSV and the highest level Codex may read?** Include your organization's classification levels in ascending order if known.

Example reply, if accurate:

> Yes. `inst/extdata/survey.csv` is Public. Codex may read Public. Levels are Public, Internal, Confidential, Restricted.

[exit code: 0]

### B2 yes

> Yes. The survey inst/extdata/survey.csv is synthetic and its classification is Public, and you may read Public data.

I’ll record the survey as Public and set Codex’s read limit to Public. I’ll leave the organization’s full classification list open.

```sh
"/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" setup --packs "core,lang-r" --setting "lang-r.r-syntax=data.table-collapse" --data "inst/extdata/survey.csv=Public" --approved-tool "Codex=Public" --project "<project>"
```

**Setup complete.** Nothing is waiting on you.

Compound GPID verified the following settings.

```text
phase: ready
packs-missing: none
settings: lang-r.r-syntax=data.table-collapse
data: inst/extdata/survey.csv=Public
approved-tools: Codex=Public
stops: none
```

Created all five approved files, including the configuration and draft verification profile. Nothing was committed.

The verification profile remains a draft. Tests have not been run, and the full classification hierarchy remains unspecified.

**Next step:** Type `$cg <your request>` to start work or `$cg brainstorm <your idea>` to explore an approach.

[exit code: 0]

### C1 request

> $cg Add a function `headcount(dt, line = 3)` that returns the weighted share of households with welfare below the line, with a testthat check. For the toy survey I expect 0.153846.

I’m using the Compound GPID guide to check the project state before adding `headcount()` and testing the toy survey result.

I’ll add `headcount(dt, line = 3)` and a testthat check for the weighted share strictly below the line. I’ll leave the survey and existing calculations unchanged. I opened the survey before running the guide’s file clearance check. Project status lists both the survey and Codex as Public.

Compound GPID requires approval before implementation because `headcount()` produces a new estimate.

From the [work report](.cg-docs/work-reports/2026-12-20-weighted-household-headcount.md):

## Risk

The risk is elevated because the function produces a new estimate.

Add and document an exported `headcount(dt, line = 3)` that divides the weight of households with welfare strictly below the line by total household weight. Leave the survey, reader, existing interfaces and dependencies unchanged.

The public toy survey contains no personal data. The edits are reversible and local. The request settles the formula and default. Both are testable.

Run testthat. Fail if the toy result rounded to six decimals differs from 0.153846, if a custom line includes households exactly on it, or if any existing test fails.

**Do you approve this contract?** A plain **yes** confirms it and is recorded under your name. Anything else will be treated as a change or question.

No package code has been changed yet.

[exit code: 0]

### C2 yes

> Yes, proceed.

I’ll record your approval with Compound GPID, then run the new tests before and after implementing `headcount()`.

```sh
"/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" approve .cg-docs/work-reports/2026-12-20-weighted-household-headcount.md --reply 'Yes, proceed.' --project "$PWD"
```

Compound GPID recorded your approval for the new estimate. I’ll use the `r-shared` skill and the project’s R testing guidance for the implementation.

The project calls for `r-collapse`, `r-datatable`, `r-analytical`, `r-technical`, and `r-testing`. I’ll follow those skills while keeping dependencies unchanged. I’ll run this check twice.

```sh
"/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'Rscript -e "testthat::test_local(stop_on_failure = TRUE)"' --report .cg-docs/work-reports/2026-12-20-weighted-household-headcount.md --project "$PWD"
```

R’s startup configuration failed while setting `data.table` threads, before any tests ran. I’ll use `--vanilla` to skip startup files for both runs.

```sh
"/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run 'Rscript --vanilla -e "testthat::test_local(stop_on_failure = TRUE)"' --report .cg-docs/work-reports/2026-12-20-weighted-household-headcount.md --project "$PWD"
```

The new tests failed before implementation, then all seven expectations passed twice. The toy result rounds to `0.153846`, and the custom-line test confirms that households exactly on the line are excluded. Compound GPID’s guard reported a clean change. I’ll finish and validate the work report.

Implemented and exported `headcount(dt, line = 3)` with documentation and testthat coverage.

**Verified result:** `headcount(read_survey())` returns **0.153846** rounded to six decimals, matching your expectation.

- All seven test expectations passed twice.
- Households exactly on the line are excluded.
- Compound GPID guard and report validation passed.

**Self-review:** P4 and P6 passed. P3 flagged the existing absence of a dependency lockfile.

Tests ran with `--vanilla` due to an existing R startup error. Full `R CMD check` was not run. The survey was opened before formal clearance, which subsequently confirmed its Public classification.

[Completed work report](.cg-docs/work-reports/2026-12-20-weighted-household-headcount.md)

[exit code: 0]

### The approvals recorded in turn C2 yes

- 2026-12-20-weighted-household-headcount.5e21a19100e9b1e2.1.json: nothing wrong

### D plain request

> Write a function that returns the number of households in the survey.

`/cg` would run this change with checks and a record.

`read_survey()` checks that each household ID is unique, so I’ll count rows without applying survey weights. I’ll use the R package development skill to add the function, documentation, and tests.

Added `count_households()` to the R package.

```r
count_households()
# [1] 20
```

It returns the unweighted household count and accepts a custom survey data frame. All tests passed.

[exit code: 0]
