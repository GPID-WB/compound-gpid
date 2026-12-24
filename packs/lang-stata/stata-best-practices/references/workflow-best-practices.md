# Stata Workflow Best Practices

## Contents

- [Project Organization and Folder Structure](#project-organization-and-folder-structure)
- [Master Do-Files and Modular Code](#master-do-files-and-modular-code)
- [Version Control with Git](#version-control-with-git)
- [Reproducible Research Practices](#reproducible-research-practices)
- [Code Commenting and Documentation](#code-commenting-and-documentation)
- [Data Management Best Practices](#data-management-best-practices)
- [Testing and Validation](#testing-and-validation)
- [Debugging Strategies](#debugging-strategies)
- [Performance Optimization](#performance-optimization)
- [Common Mistakes to Avoid](#common-mistakes-to-avoid)
- [Collaboration](#collaboration)

## Project Organization and Folder Structure

### Recommended Directory Layout

```
MyProject/
├── data/
│   ├── raw/              # Original, untouched data (READ ONLY)
│   ├── intermediate/     # Partially processed data
│   └── final/           # Analysis-ready datasets
├── code/
│   ├── 00_master.do     # Master script that runs everything
│   ├── 00_setup.do      # Project paths
│   ├── 01_import.do     # Data import scripts
│   ├── 02_clean.do      # Data cleaning
│   ├── 03_construct.do  # Variable construction
│   ├── 04_analysis.do   # Statistical analysis
│   ├── 05_tables.do     # Table and figure generation
│   └── 06_robustness.do # Optional checks
├── output/
│   ├── tables/
│   ├── figures/
│   └── logs/
├── documentation/
│   ├── codebook.xlsx
│   └── methods.md
├── .gitignore
└── README.md
```

### Creating the Structure

Run it once from the project folder, so that every path is relative to it:

```stata
foreach dir in data code output documentation {
    mkdir "`dir'"
}
foreach subdir in raw intermediate final {
    mkdir "data/`subdir'"
}
foreach subdir in tables figures logs {
    mkdir "output/`subdir'"
}
```

### Path Management with Global Macros

**00_setup.do**, called by the master do-file (`clear all` stays in the master: here it would delete the master's globals):
```stata
version 19
// Run the master from the project root.
global project "`c(pwd)'"
global data "$project/data"
global raw "$data/raw"
global intermediate "$data/intermediate"
global final "$data/final"
global code "$project/code"
global output "$project/output"
global tables "$output/tables"
global figures "$output/figures"
global logs "$output/logs"
foreach dir in data raw intermediate final code output tables figures logs {
    if !direxists("${`dir'}") {
        display as error "Missing directory: `dir'"
        exit 601
    }
}
```

Run the master from the project folder. For separate roots, see `packages/repkit.md`.

### Output Versioning

Do not put the date in an output's name: a date from the clock makes two runs of the same code write different files, and git already keeps each version.

```stata
export excel using "output/tables/table1.xlsx", replace
```

### Using profile.do

See `help profile` for startup files.

Keep project paths and package installs out of `profile.do`: it runs only on your computer, so a project that needs it does not run on another. Paths come from `reproot`, and packages from the project's folder that `repado` points to.

---

## Master Do-Files and Modular Code

### Master Do-File Template

```stata
version 19
/*******************************************************************************
MASTER DO-FILE: Project Title
Author: Your Name | Date: 2025-11-23
Description: Runs the complete analysis pipeline.
Requires: Stata 19, repkit, estout, outreg2, reghdfe
*******************************************************************************/

clear all
macro drop _all
set varabbrev off              // Require full variable names
log close _all                 // returns 0 when no log is open

* Start the timer
timer clear 1
timer on 1

* Define project paths
which repkit
do "code/00_setup.do"

* Read packages only from the project's ado folder, where they are pinned
repado using "$code/ado"
foreach pkg in estout outreg2 reghdfe ftools {
    which `pkg'
}

* Create master log
log using "$logs/master.log", replace text name(master)

* Execute pipeline with verification
foreach step in 01_import 02_clean 03_construct 04_analysis 05_tables {
    display as result _newline "{hline 80}"
    display as result "Running: `step'.do"
    display as result "{hline 80}"
    do "$code/`step'.do"
}

* Optional robustness section
local run_robustness = 0
if `run_robustness' {
    do "$code/06_robustness.do"
}

* Report runtime
timer off 1
timer list 1

log close master
```

**Tip**: Verify expected outputs between steps:
```stata
capture confirm file "$intermediate/merged_data.dta"
if _rc {
    display as error "ERROR: 01_import.do did not produce expected output"
    exit 601
}
```

### Modular Specifications with Loops

```stata
local spec1 "age education"
local spec2 "age education experience"
local spec3 "age education experience female"

forvalues i = 1/3 {
    regress income `spec`i''
    estimates store spec`i'

    outreg2 using "$tables/regressions.xls", ///
        excel label ctitle("Spec `i'") ///
        `=cond(`i'==1, "replace", "append")'
}

estimates table spec1 spec2 spec3, star stats(N r2 r2_a)
```

### Reusable Programs

```stata
capture program drop make_regtable
if _rc & _rc != 111 exit _rc          // 111: the program was not defined yet
program define make_regtable
    syntax varlist, DEPvar(varname) [OUTfile(string) TITle(string)]

    if "`outfile'" == "" local outfile "$tables/regression_table.xls"
    if "`title'" == "" local title "Regression Results"

    regress `depvar' `varlist'

    outreg2 using "`outfile'", ///
        excel replace label title("`title'") ctitle("`depvar'") dec(3)
end

make_regtable age education experience, ///
    depvar(income) outfile("$tables/income_regression.xls")
```

---

## Version Control with Git

### .gitignore for Stata

```.gitignore
# Stata temporary files
*.tmp
*.smcl
*.stswp
*.gph

# Large data files
*.dta
data/raw/*.csv
*.zip

# Regenerable logs
output/logs/*.log
output/logs/*.smcl

# OS files
.DS_Store
Thumbs.db

# Large output
*.pdf
output/figures/*.png

# Keep directory structure
!.gitkeep
```

### .gitattributes

```.gitattributes
# Stata files are binary
*.dta binary
*.gph binary

# Text files with LF line endings
*.do text eol=lf
*.ado text eol=lf
```

### Managing Data with Git

**Challenge**: .dta files are binary and often large.

```stata
// Record once at intake. Keep the signature separate from the source.
use "$raw/original_data.dta", clear
datasignature set, saving("$intermediate/original_data.sig")

// On later runs execute just these two lines.
use "$raw/original_data.dta", clear
datasignature confirm using "$intermediate/original_data.sig"
```

Keep data files out of version control.

### Do-File Version Headers

```stata
/*******************************************************************************
PROJECT: Analysis of Income Determinants
FILE:    04_analysis.do
AUTHOR:  Your Name
CREATED: 2025-01-15 | UPDATED: 2025-11-23

VERSION HISTORY:
v2.0 (2025-11-23): Major revision using new data
v1.2 (2025-02-15): Fixed standard error clustering
v1.1 (2025-02-01): Added education controls

INPUTS:  $final/analysis.dta
OUTPUTS: $tables/main_results.xlsx
DEPENDS: estout (ssc install estout)
*******************************************************************************/
```

---

## Reproducible Research Practices

### Reproducibility Checklist

- All code runs from master do-file without manual intervention
- All file paths use global macros (no hard-coded paths)
- All random number generators seeded
- `version` specified at top of every do-file
- All community packages pinned in the project's folder that `repado` points to, with that folder and the `repadolog` output committed; no package installed at run time
- All data sources documented with access dates
- All sample restrictions justified and documented

### Recording the Research Environment

```stata
version 19
log using "$output/logs/system_info.log", replace text

display c(stata_version)

* Check key package versions
foreach pkg in estout outreg2 reghdfe ftools {
    capture which `pkg'
    if !_rc {
        which `pkg'
    }
    else {
        display "`pkg': NOT INSTALLED"
    }
}

query memory
log close
```

### Seeding Random Number Generators

```stata
version 19
set seed 20251123

* Document seed in bootstrap/simulation code
bootstrap avg = r(mean), reps(1000) seed(20251123): ///
    summarize income

* For multiple random operations, use different seeds
set seed 20251123
generate random1 = runiform()
set seed 20251124
generate random2 = runiform()
```

### Pinning Packages

Install each package once, by a person at the Stata prompt, into the project's ado folder that `repado` points to; then commit that folder and the `repadolog` output. A do-file never installs a package: an install at run time takes whatever version SSC holds that day, so two runs can use two versions. `which` without `capture` stops the run when a package is missing.

```stata
repado using "$code/ado"
repadolog, save
foreach pkg in estout outreg2 reghdfe ftools winsor2 coefplot {
    which `pkg'
}
```

### Codebook Export

```stata
preserve
    describe, replace clear
    export excel using "$documentation/variables.xlsx", firstrow(variables) replace
restore
```

### Dynamic Documents

```stata
dyndoc "analysis_report.md", replace
```

---

## Code Commenting and Documentation

### Comment Types

```stata
* Single-line comment (most common)
summarize income  // Inline comment

/*
Multi-line comment block
*/

/// Line continuation (not a comment per se)
regress income age education ///
        experience gender

*! Special comment for ado-file headers (preserved in help)
*! Version 1.0 2025-11-23
```

### Commenting: Explain WHY, Not WHAT

```stata
// Restrict the sample before calculating the caps.
keep if inrange(age,<working_age_min>,<working_age_max>)
winsor2 income, suffix(_cap) cuts(<lower_percentile> <upper_percentile>)
gen double ln_capped = log(income_cap) if income_cap>0 & !missing(income_cap)
```

### Document Complex Logic and Sample Selection

```stata
// Example eligibility rules. Count actual rows at both stages.
count
keep if inrange(age,25,65) & !missing(income,education,hours_worked)
keep if education>=12 & hours_worked>=20
count
```

### Variable Documentation

```stata
generate log_income = log(income)
label variable log_income "Natural log of annual income (2024 USD)"
note log_income: Created from income variable on 2025-11-23
note log_income: Missing if income <= 0

label define education_lbl ///
    1 "Less than high school" ///
    2 "High school graduate" ///
    3 "Some college" ///
    4 "Bachelor's degree" ///
    5 "Graduate degree"
label values education education_lbl
```

---

## Data Management Best Practices

### Core Principles

1. **Never modify raw data** -- always save to intermediate/final
2. All changes documented in code
3. Validate at every step with assertions
4. Use `datasignature` to verify raw data integrity

### Variable Naming Conventions

```stata
generate double ln_income = log(income_total)
generate byte d_employed = (employment_status == 1) if !missing(employment_status)
egen double z_income = std(income)
rename income income_2024
```

### Data Validation Program

```stata
capture program drop validate_data
if _rc & _rc != 111 exit _rc          // 111: the program was not defined yet
program define validate_data

    * Check for duplicate IDs
    isid id

    * Validate required variables exist
    foreach var in id age income education {
        confirm variable `var'
    }

    * Validate ranges
    quietly count if !inrange(age, 0, 120) & !missing(age)
    if r(N) > 0 {
        display as error "`r(N)' observations with invalid age"
        error 459
    }

    * Missing value patterns
    misstable summarize, all
end
```

### Assertions for Quality Control

```stata
assert !missing(id)
assert inrange(age, 0, 120) | missing(age)
assert inlist(gender, 0, 1, .)
assert income >= wage_income if !missing(income, wage_income)
isid id  // ID must uniquely identify observations

* Custom assertion with informative error
capture assert !missing(income) & income > 0 if employed == 1
if _rc {
    quietly count if (missing(income) | income <= 0) & employed == 1
    display as error "`r(N)' employed individuals with missing or nonpositive income"
    error 459
}
```

### Missing Data Handling

```stata
* Comprehensive missing analysis
misstable summarize
misstable patterns income education employment, frequency

* Create missing indicators
foreach var in income education employment {
    generate byte miss_`var' = missing(`var')
    label variable miss_`var' "Missing indicator for `var'"
}

// Differences can reveal selection. Similar means cannot prove random missingness.
quietly summarize miss_income
if r(min)==0 & r(max)==1 {
    ttest age, by(miss_income)
}
```

### Standardize Missing Value Codes

Read the codebook first: which variables use which codes, and whether a code such as 999 is also a real value of some variable. Then turn each code into its own extended missing value (`.a`, `.b`, `.c`), on the named numeric variables only, so that the reason for each missing value is kept. A loop over every variable would stop on the first string variable and erase real values that equal a code.

```stata
codebook income hours_worked, compact
mvdecode income hours_worked, mv(-99 = .a \ -98 = .b \ -97 = .c)
```

---

## Testing and Validation

### Test Harness Pattern

```stata
program define run_tests
    version 19
    preserve
    use "$final/analysis.dta", clear
    isid id
    restore
end
run_tests
```

### Unit Testing Custom Programs

See `stata-testing/references/test-scaffolding.md` for tests with simulated data.

### Regression Validation

```stata
regress income age education experience

* Multicollinearity
quietly vif
* VIF > 10 indicates concern

* Residual normality
predict resid, residuals
quietly sktest resid

* Heteroskedasticity
quietly estat hettest
// Compare with <significance_level> as a diagnostic.

* Influential outliers
predict cooksd, cooksd
quietly count if e(sample) & !missing(cooksd) & cooksd > 4/e(N)

drop resid cooksd
```

### K-Fold Cross-Validation

```stata
version 19
set seed 20251123
local k = 10

* Random folds; folds from mod(_n, `k') follow the row order, not the seed
splitsample, generate(fold) nsplit(`k')
matrix results = J(`k', 2, .)
matrix colnames results = rmse corr_sq

forvalues i = 1/`k' {
    quietly regress income age education experience if fold != `i'
    quietly predict double yhat if fold == `i'
    quietly generate double error = (income - yhat)^2 if fold == `i'
    quietly summarize error if fold == `i'
    matrix results[`i', 1] = sqrt(r(mean))
    quietly correlate income yhat if fold == `i'
    matrix results[`i', 2] = r(rho)^2
    drop yhat error
}

matrix list results
drop fold
```

### Sensitivity Analysis

```stata
quietly regress income age education experience
estimates store baseline

quietly regress income c.age##c.age education experience
estimates store alt_quadratic

quietly regress income age education experience if age >= 25
estimates store alt_sample

quietly regress income age education experience, robust
estimates store alt_robust

esttab baseline alt_quadratic alt_sample alt_robust ///
    using "$tables/sensitivity.rtf", ///
    label star(* <one_star_p> ** <two_star_p> *** <three_star_p>) ///
    stats(N r2, labels("Observations" "R-squared")) ///
    title("Sensitivity Analysis") replace
```

---

## Debugging Strategies

### Debugging Tools

#### Trace Mode

```stata
set tracedepth 2
set trace on
summarize income
set trace off
```

#### Pause for Interactive Inspection

See `help pause` for interactive debugging.

#### Return Code Handling

```stata
capture noisily merge 1:1 id using "$data/other.dta", assert(match) nogenerate
local rc = _rc
if `rc' {
    display as error "Merge failed with code `rc'"
    exit `rc'
}
```

#### Profiling with set rmsg

```stata
set rmsg on
* Timing info appears after each command
summarize income
regress income age education
set rmsg off
```

### Common Error Patterns and Fixes

| Error | Code | Cause | Fix |
|-------|------|-------|-----|
| `r(111)` | variable not found | Misspelled name | Check `describe` |
| `r(2000)` | no observations | All obs excluded by `if` | Check conditions with `count if ...` |
| `r(109)` | type mismatch | Mixing strings and numbers | Check types and invalid values before conversion |
| `r(5)` | not sorted | `by:` requires sorted data | Use `bysort` instead of `by` |
| `r(110)` | already defined | Variable already exists | `capture drop var`, then `if _rc & _rc != 111 exit _rc` (111: not found), before `generate` |

### Debugging a Merge

```stata
* Before merging, inspect both sides
use "$data/dataset1.dta", clear
describe id
codebook id
duplicates report id

use "$data/dataset2.dta", clear
describe id                        // Check type matches dataset1
codebook id
duplicates report id

* Merge with diagnostic variable
use "$data/dataset1.dta", clear
merge 1:1 id using "$data/dataset2.dta", generate(_merge_debug)
tabulate _merge_debug
count if _merge_debug == 1        // Only in master
count if _merge_debug == 2        // Only in using
```

---

## Performance Optimization

### Timing Code

```stata
timer clear
timer on 1
summarize income
timer off 1

timer on 2
regress income age education
timer off 2

timer list
```

### Efficient Data Loading

```stata
use id income age education year using "$data/huge_dataset.dta" if year==2024, clear
drop year
```

### Vectorize Instead of Loop

```stata
gen byte income_cat = 1 if income < 25000
replace income_cat = 2 if income >= 25000 & income < 50000
replace income_cat = 3 if income >= 50000 & !missing(income)
```

### Efficient Loops

```stata
* BAD: Loading data inside loop
forvalues year = 2000/2020 {
    use "$data/panel.dta", clear     // Reloads every iteration!
    keep if survey_year == `year'
    summarize income
}

* GOOD: Load once, use preserve/restore
use "$data/panel.dta", clear
forvalues year = 2000/2020 {
    preserve
    keep if survey_year == `year'
    summarize income
    restore
}

* BEST: Use bysort when possible
use "$data/panel.dta", clear
bysort survey_year: egen mean_income = mean(income)
```

### Data Type Optimization

```stata
compress
// Check the range before storing ages as bytes.
assert inrange(person_age,0,100) & person_age==floor(person_age)
generate byte age = person_age
```

### Memory Management with Frames (Stata 16+)

```stata
local start = c(frame)
frame create demographics
frame demographics: use "$data/demographics.dta"

frame create income
frame income: use "$data/income.dta"

* Switch without loading/unloading
frame change demographics
summarize age

frame change income
summarize income

frame change `start'
frame drop demographics income
```

### Efficient Merging

```stata
* Pre-sort for faster merge; the key must be unique and every row must match
isid id
sort id
merge 1:1 id using "$data/large2_sorted.dta", sorted assert(match) nogenerate
```

### Parallel Processing

`parallel` is pinned with `repado`, like any package. Give each child process its own fixed seed with `seeds()`; without it, `parallel` draws the seeds itself.

---

## Common Mistakes to Avoid

### Top Gotchas

**1. Missing values are treated as +infinity in comparisons**

Wrong: `(income > 50000)` is true for a missing income, so `generate high_income = (income > 50000)` sets 1 for each missing income. Right:
```stata
generate high_income = (income > 50000) if !missing(income)
```

**2. Overwriting raw data**
```stata
use "$raw/original.dta", clear
keep if age>=18 & !missing(age)
save "$intermediate/filtered.dta", replace
```

**3. Not validating merges**
```stata
merge 1:1 id using "$data/other.dta"
tabulate _merge
assert _merge == 3   // Or handle non-matches
drop _merge
```

**4. Confusing = and ==**
```stata
generate employed = (status == 1) if !missing(status)
```

**5. Not checking for duplicates before merge**
```stata
isid id
merge 1:1 id using "$data/other.dta", assert(match) nogenerate
```

**6. Using `by:` without sorting**
```stata
isid id year
bysort id (year): generate first = _n == 1
```

**7. Forgetting preserve/restore**
```stata
preserve
collapse (mean) income, by(state)
* ... use collapsed data ...
restore
```

**8. Not setting seed**

Wrong: a draw such as `runiform()` with no `set seed` above it gives other numbers at each run. Right:
```stata
version 19
set seed 20251123
generate random_sample = runiform()
```

**9. Ignoring return codes from capture**

Wrong: `capture some_command` with no test of `_rc` after it goes on as if the command had worked. Right:
```stata
capture confirm numeric variable income
local rc = _rc
if `rc' exit `rc'
```

**10. Using egen when summarize suffices**
```stata
quietly summarize income
generate double mean_income = r(mean)
```

**11. Not specifying version**
```stata
* At top of every do-file:
version 19
```

**12. Forgetting to close log files**
```stata
version 19
* Close any log left open; log close _all returns 0 when none is open
log close _all
log using "analysis.log", replace
* ... work ...
log close
```

**13. Forgetting quotes around string labels**
```stata
label variable income "Annual income in USD"
```

**14. Not compressing before save**
```stata
compress
save "$final/analysis.dta", replace
```

**15. Using wrong weight type**
```stata
* pweight = probability/sampling weights (most survey data)
regress income age [pweight = survey_weight]

* aweight = analytic/precision weights
regress income age [aweight = cell_size]
```

---

## Collaboration

### Style Guide Essentials

```stata
* Variables: lowercase_with_underscores
* Files: numbered_descriptive_names.do
* Indent: 4 spaces (not tabs)
* Max line length: 80 chars, use /// for continuation
* Blank line between sections
* Space after commas, around symbols such as + and =

* GOOD:
egen age_group = cut(age), ///
    at(18, 25, 35, 45, 55, 65, 100) ///
    label
```

### Team Setup File

```stata
version 19
set varabbrev off
do "code/00_setup.do"
repado using "$code/ado"
```

### Shared Utility Functions

For winsorizing, do not write your own program: use `winsor2` (see `packages/winsor.md`; it takes no weights, so its cut-offs on survey data are unweighted), or compute the cut-offs with `_pctile`, which stores any percentile in `r(r1)`, `r(r2)`. `summarize, detail` stores only the 1st, 5th, 10th, 25th, 50th, 75th, 90th, 95th and 99th percentiles, so reading `r(p2)` gives a missing value.

```stata
* lib/team_functions.do -- source this in master do-file

capture program drop export_regression
if _rc & _rc != 111 exit _rc          // 111: the program was not defined yet
program define export_regression
    syntax using/, [TITle(string) replace append]
    outreg2 using "`using'", excel label title("`title'") dec(3) `replace' `append'
end
```

### Data Dictionary Generation

```stata
use "$final/analysis.dta", clear
describe, replace clear
export excel using "$documentation/data_dictionary.xlsx", firstrow(variables) replace
```

---

## Running Stata from the Command Line

A coding agent can execute Stata code by running `.do` files in batch mode from the terminal. This is how to run Stata non-interactively.

### Finding the Stata Binary

Stata on macOS is a `.app` bundle. The actual binary is inside it. Common locations:

```
# Stata 18 / StataNow (most common)
/Applications/Stata/StataMP.app/Contents/MacOS/stata-mp
/Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp

# Other editions (SE, BE)
/Applications/Stata/StataSE.app/Contents/MacOS/stata-se
/Applications/Stata/StataBE.app/Contents/MacOS/stata-be
```

If Stata isn't on `$PATH`, find it with: `mdfind -name "stata-mp" | grep MacOS`

### Batch Mode (`-b`)

```bash
# Run a .do file in batch mode — output goes to <filename>.log
/Applications/Stata/StataMP.app/Contents/MacOS/stata-mp -b do analysis.do

# If stata-mp is on PATH (e.g., via symlink or alias):
stata-mp -b do analysis.do
```

- `-b` = batch mode (non-interactive, no GUI)
- Output (everything Stata would display) is written to `analysis.log` in the working directory
- The exit code is 0 even when the do-file stops on an error (measured in StataNow 19.5, and with `exit _rc, STATA clear` too), so it says nothing about success
- The log file contains all output, including error messages: an error line is `r(<code>);` at the start of a line. A check runs the do-file through `scripts/run_do.py` of `stata-shared`, which reads the log and exits 1 on such a line

### Running Inline Stata Code

To run a quick Stata snippet, write it to a scratch `.do` file:

```bash
# Write a scratch .do file in the working folder and run it; its log is written to the working folder
cat > stata_run.do << 'EOF'
version 19
sysuse auto, clear
summarize price mpg
EOF
stata-mp -b do stata_run.do
cat stata_run.log
```

### Checking Results

```bash
# Batch Stata exits 0 even on an error: fail when the log holds an error line
python3 path/to/stata-shared/scripts/run_do.py tests/run_tests.do

# Search the log for pass/fail
grep -E "PASS|FAIL|error|r\\([0-9]+\\)" run_tests.log
```

### Tips

- Keep `clear all` in the master. It clears data and programs. `macro drop _all` clears globals.
- **No `set more off`** — `more` is already off by default, in batch mode too, so the line is not needed.
- **Log files overwrite silently** — `analysis.do` always writes to `analysis.log` in the current directory. If you run multiple `.do` files, check the right log.
- **Working directory** — Stata's working directory is wherever you run the command from, not where the `.do` file lives. Run it from the project folder, or set the root with `reproot`; an absolute path breaks on another computer.
