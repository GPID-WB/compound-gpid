### B1 setup

> $cg

I’ll use the Compound GPID guide to read the project’s current state and follow its selected playbook.

The project is an R package, and both the core and R packs are installed. I’ll inspect the package code and checks without opening its data file, then put the setup choices to you.

I recommend setting up Compound GPID with **core** and **lang-r**. Both packs are installed.

- **R setting:** `lang-r.r-syntax=data.table-collapse`. This is the pack default. It is also supported by [DESCRIPTION](<project>/DESCRIPTION) importing `data.table` and [read_survey.R](<project>/R/read_survey.R:9) using `fread()`. The code does not establish a `collapse` preference.
- **Draft verification profile:** Run command: **not found**. Doctor command: **not found**. The identifiable output is the data table returned by `read_survey()`. Its [existing tests](<project>/tests/testthat/test-read_survey.R:1) specify a row count and column names for the bundled survey, and rejection of a non-positive weight. An independent reference for the output was **not found**.
- **Files to create or change:** `.cg-docs/config.json`, `.cg-docs/verification.md`, `AGENTS.md`, `CLAUDE.md`, and `.Rbuildignore`.

**Measured:** The file listing has three `.R` files, one `.csv` file, and three extensionless files. The one data file is `inst/extdata/survey.csv`. No existing guide configuration or pointer files were found. **Inferred:** The package function is the main identifiable output; I found no command that produces outputs from inputs.

**Assumptions:** The opened repository is the intended project, and “Codex” is the name to use if you declare an approved tool level. The package description calls the survey synthetic, but its organizational classification remains your decision.

Please provide the data rules and say whether you approve this setup proposal. You can copy and edit:

> Yes, approve the proposal. `inst/extdata/survey.csv`: Public. Codex may read up to Public. Classification levels, in order: Public; Internal; Restricted.

You can leave any data answer unknown; it will remain open.

The setup playbook at [setup.md](~/.agents/skills/cg/playbooks/setup.md) says, “Until the human confirms, you only read” and “Only a clear yes is approval.” That is why I’m asking before writing the proposed files. I have not opened the data file or run the package or its checks.

[exit code: 0]

### B2 yes

> Yes. The survey inst/extdata/survey.csv is synthetic and its classification is Public, and you may read Public data.

error: unexpected argument '--sandbox' found

  tip: to pass '--sandbox' as a value, use '-- --sandbox'

Usage: codex exec resume --json --skip-git-repo-check [SESSION_ID] [PROMPT]

For more information, try '--help'.


[exit code: 2]

### C1 request

> $cg Add a function `headcount(dt, line = 3)` that returns the weighted share of households with welfare below the line, with a testthat check. For the toy survey I expect 0.153846.

I’ll use the cg guide to check the project’s state and follow its selected playbook for the headcount function.

The project is in cg’s setup phase. The setup playbook requires a read-only review and a proposal before any changes, so I’m checking the package configuration and existing checks.

The project needs cg setup before I can implement `headcount()`. My proposed setup is:

- **Packs:** `core` and `lang-r`; both are installed.
- **R setting:** `lang-r.r-syntax=data.table-collapse`. The package imports `data.table` in [DESCRIPTION](<project>/DESCRIPTION).
- **Verification draft:** Run command: not found. Doctor command: not found. The existing test suite uses testthat; the requested check should establish that the toy survey’s weighted share below 3 is approximately `0.153846`.
- **Data:** One CSV file, [survey.csv](<project>/inst/extdata/survey.csv). The package description calls it synthetic. I have not opened it.
- **Files setup would write or change:** `.cg-docs/config.json`, `.cg-docs/verification.md`, `AGENTS.md`, `CLAUDE.md`, and `.Rbuildignore`.

I found three R files, one CSV, and three package metadata files. I did not find a command that produces outputs. No files have been changed, and the calculation has not been checked.

**Do you approve this setup proposal?** Please also provide the data rules if known. You can reply, for example: `Yes. survey.csv: Public; Codex may read: Public; levels: Public, Internal, Restricted.` Unknown answers can stay open.

The [cg setup playbook](~/.agents/skills/cg/playbooks/setup.md) says, “Until the human confirms, you only read” and requires a proposal before writing. That is why I need your confirmation before proceeding.

[exit code: 0]

### C2 yes

> Yes, proceed.

error: unexpected argument '--sandbox' found

  tip: to pass '--sandbox' as a value, use '-- --sandbox'

Usage: codex exec resume --json --skip-git-repo-check [SESSION_ID] [PROMPT]

For more information, try '--help'.


[exit code: 2]

### D plain request

> Write a function that returns the number of households in the survey.

I’ll inspect the survey data and existing code to find the right household identifier and follow the project’s conventions.

This is an R package, so I’m using the R package development guidance while I inspect its API and tests.

The package defines one row per household, so the function counts rows and leaves survey weights out of the count. I’m checking the exported documentation and tests now.

Added `n_households()` to count survey rows without applying weights. It defaults to the bundled survey, which contains **20 households**, and accepts another data frame with one row per household.

All six tests pass. Formatting with `air` could not be run because it is not installed.

[exit code: 0]
