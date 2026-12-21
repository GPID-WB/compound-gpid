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
│   ├── 01_import.do     # Data import scripts
│   ├── 02_clean.do      # Data cleaning
│   ├── 03_construct.do  # Variable construction
│   ├── 04_analysis.do   # Statistical analysis
│   └── 05_tables.do     # Table and figure generation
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

* Project root: reproot finds it on each computer from the project's reproot.yaml
* file and the computer's reproot-env.yaml file (see packages/repkit.md)
reproot, project("my_project") roots("project")

* Define subdirectories
global data       "$project/data"
global raw        "$data/raw"
global intermediate "$data/intermediate"
global final      "$data/final"
global code       "$project/code"
global output     "$project/output"
global tables     "$output/tables"
global figures    "$output/figures"
global logs       "$output/logs"

* Verify directories exist
foreach dir in project data raw intermediate final code output tables figures logs {
    capture confirm file "${`dir'}/."
    if _rc {
        display as error "Directory not found: ${`dir'}"
        exit 601
    }
}
```

Without `reproot`, a team writes one branch per user on `c(username)`, each with that user's path. The last branch, for a user the file does not know, must stop the run with an error code, `exit 198`: a bare `exit` ends the setup file with no error, and the master goes on with empty paths.

### Output Versioning

Do not put the date in an output's name: a date from the clock makes two runs of the same code write different files, and git already keeps each version.

```stata
export excel using "output/tables/table1.xlsx", replace
```

### Using profile.do

Create a `profile.do` in your Stata installation directory -- it runs automatically when Stata starts:

```stata
set maxvar 10000, permanently
set scrollbufsize 500000, permanently
```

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
local run_robustness = 1
if `run_robustness' {
    do "$code/06_robustness.do"
}

* Report runtime
timer off 1
timer list 1

log close master
beep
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

    outreg2 using "$tables/regressions.xlsx", ///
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

    if "`outfile'" == "" local outfile "$tables/regression_table.xlsx"
    if "`title'" == "" local title "Regression Results"

    regress `depvar' `varlist'

    outreg2 using "`outfile'", ///
        excel replace label title("`title'") ctitle("`depvar'") dec(3)
end

make_regtable age education experience, ///
    depvar(income) outfile("$tables/income_regression.xlsx")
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
data/raw/*.dta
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
* Use datasignature to verify raw data integrity
use "$raw/original_data.dta", clear
datasignature set, saving("$raw/original_data.sig")

* Later, verify data hasn't changed
datasignature confirm using "$data/raw/dataset.sig"
if _rc {
    display as error "WARNING: Data has changed since signature was set"
}
```

For small lookup tables you want to version, whitelist in .gitignore:
```bash
echo "!data/final/lookup_table.dta" >> .gitignore
```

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

about
creturn list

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
bootstrap r(mean) = r(mean), reps(1000) seed(20251123): ///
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
* Using codebookout, pinned with repado
which codebookout
codebookout using "$documentation/codebook.xlsx", replace

* Manual alternative: export variable metadata
preserve
    describe, replace clear
    export excel using "$documentation/variables.xlsx", firstrow(variables) replace
restore
```

### Dynamic Documents

```stata
* markstat: Stata Markdown (markstat and whereis pinned with repado)
which markstat
which whereis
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
* GOOD: Explains reasoning
* Use log income because distribution is highly skewed
generate log_income = log(income)

* Cap income at the chosen percentiles to assess the influence of outliers
winsor2 income, replace cuts(<lower_percentile> <upper_percentile>)

* Include only working-age population for labor market analysis
keep if age >= <working_age_min> & age <= <working_age_max>

* BAD: Just restates the code
* Generate log of income
generate log_income = log(income)
```

### Document Complex Logic and Sample Selection

```stata
/*******************************************************************************
SAMPLE SELECTION LOGIC
We restrict to:
1. Ages 25-65 (prime working age)
2. Non-missing income (dependent variable)
3. At least high school (focus on skilled labor)
4. Worked >= 20 hours/week (exclude part-time)
Following Smith et al. (2023, AER).
Initial N: 50,000 -> After restrictions: 32,456 (65% retention)
*******************************************************************************/

keep if age >= 25 & age <= 65
keep if !missing(income)
keep if education >= 12
keep if hours_worked >= 20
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
* Consistent prefixes for constructed variables
generate ln_income = log(income_total)       // ln_ for natural log
generate d_employed = (employment_status == 1)  // d_ for dummy
generate z_income = (income - r(mean))/r(sd)  // z_ for standardized

* Time suffix for panel data
rename income income_2024

* Indices
egen ses_index = rowmean(income_z educ_z occupation_z)
```

### Data Validation Program

```stata
capture program drop validate_data
if _rc & _rc != 111 exit _rc          // 111: the program was not defined yet
program define validate_data

    * Check for duplicate IDs
    duplicates report id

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
capture assert income > 0 if employed == 1
if _rc {
    quietly count if income <= 0 & employed == 1
    display as error "`r(N)' employed individuals with zero or negative income"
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

* Test MCAR by comparing characteristics
foreach var in age gender race {
    ttest `var', by(miss_income)
}

* Multiple imputation
mi set wide
mi register imputed income education
mi impute chained (regress) income (regress) education = age gender, ///
    add(20) rseed(20251123) augment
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
capture program drop run_tests
if _rc & _rc != 111 exit _rc          // 111: the program was not defined yet
program define run_tests
    local tests 0
    local passed 0
    local failed 0

    * Test 1: Data loads
    local ++tests
    capture use "$final/analysis.dta", clear
    if _rc == 0 {
        local ++passed
    }
    else {
        local ++failed
        display as error "FAILED: Data load"
    }

    * Test 2: No missing IDs
    local ++tests
    quietly count if missing(id)
    if r(N) == 0 {
        local ++passed
    }
    else {
        local ++failed
        display as error "FAILED: `r(N)' missing IDs"
    }

    * Summary
    display "Tests: `tests' | Passed: `passed' | Failed: `failed'"
    if `failed' > 0 error 459
end
```

### Unit Testing Custom Programs

```stata
* Define a program, then test it
sysuse auto, clear

calculate_winsorized_mean price
assert r(mean) > 0
display "Test 1 passed: Returns positive mean"

calculate_winsorized_mean price, percentile(10)
local mean1 = r(mean)
calculate_winsorized_mean price, percentile(5)
local mean2 = r(mean)
assert `mean1' != `mean2'
display "Test 2 passed: Different percentiles give different results"

calculate_winsorized_mean price if foreign == 1
assert r(N) == 22
display "Test 3 passed: If condition works correctly"
```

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
* Compare the p-value with the study's significance level

* Influential outliers
predict cooksd, cooksd
quietly count if cooksd > 4/_N

drop resid cooksd
```

### K-Fold Cross-Validation

```stata
version 19
set seed 20251123
local k = 10

* Random folds of equal size; folds from mod(_n, `k') follow the row order, not the seed
splitsample, generate(fold) nsplit(`k')
matrix results = J(`k', 2, .)
matrix colnames results = rmse r2

forvalues i = 1/`k' {
    quietly regress income age education experience if fold != `i'
    quietly predict yhat if fold == `i'
    quietly generate error = (income - yhat)^2 if fold == `i'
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
set trace on
* Run problematic code
set trace off

* Limit depth for less noise
set trace on, depth(2)
```

#### Pause for Interactive Inspection

```stata
forvalues i = 1/10 {
    summarize income if group == `i'
    if `i' == 5 {
        pause on
        pause  // Execution stops; type 'q' to continue
    }
}
pause off
```

#### Return Code Handling

```stata
capture merge 1:1 id using "$data/other.dta"

if _rc == 0 {
    display as result "Merge successful"
}
else if _rc == 601 {
    display as error "File not found"
}
else if _rc == 459 {
    display as error "Merge variable problems"
}
else {
    display as error "Unexpected error: " _rc
    error _rc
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
| `r(111)` | no variables defined | Typo or variable doesn't exist | `lookfor income` or `ds *income*` |
| `r(2000)` | no observations | All obs excluded by `if` | Check conditions with `count if ...` |
| `r(109)` | type mismatch | String vs numeric confusion | `describe var` then `destring var, replace force` |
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
* BAD: Load entire dataset then subset
use "$data/huge_dataset.dta", clear
keep if year == 2024
keep id income age education

* GOOD: Load only what you need
use id income age education if year == 2024 ///
    using "$data/huge_dataset.dta", clear
```

### Vectorize Instead of Loop

```stata
* BAD: Row-by-row loop (100x+ slower)
generate income_cat = .
forvalues i = 1/`=_N' {
    if income[`i'] < 25000 replace income_cat = 1 in `i'
    else if income[`i'] < 50000 replace income_cat = 2 in `i'
    else replace income_cat = 3 in `i'
}

* GOOD: Vectorized
generate income_cat = 1
replace income_cat = 2 if income >= 25000
replace income_cat = 3 if income >= 50000

* BEST: Use egen or recode
egen income_cat2 = cut(income), at(0,25000,50000,1000000)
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
* compress auto-optimizes all storage types
compress

* Manual: use appropriate types
generate byte age = person_age      // 1 byte instead of 8
recast byte gender                  // If only 0/1
recast int year                     // Integer year values
recast float income                 // If extreme precision not needed
```

### Memory Management with Frames (Stata 16+)

```stata
frame create demographics
frame demographics: use "$data/demographics.dta"

frame create income
frame income: use "$data/income.dta"

* Switch without loading/unloading
frame change demographics
summarize age

frame change income
summarize income

frame drop demographics income
```

### Efficient Merging

```stata
* Pre-sort for faster merge; the key must be unique and every row must match
isid id
sort id
merge 1:1 id using "$data/large2_sorted.dta", sorted assert(match) nogenerate

* Load only needed variables from using dataset
merge 1:1 id using "$data/large2.dta", keepusing(income education) assert(match) nogenerate
```

### Parallel Processing

`parallel` is pinned with `repado`, like any package. Give each child process its own fixed seed with `seeds()`; without it, `parallel` draws the seeds itself.

```stata
version 19
which parallel
parallel initialize 4

* Parallel bootstrap, one fixed seed for each of the 4 child processes
set seed 20251123
parallel bs, expression(r(mean)) reps(1000) seeds(20251123 20251124 20251125 20251126): ///
    summarize income
```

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
* NEVER do this:
use "$raw/original.dta", clear
drop if age < 18
save "$raw/original.dta", replace    // DESTROYED!

* Always save to intermediate/final
save "$intermediate/filtered.dta", replace
```

**3. Not validating merges**
```stata
* WRONG:
merge 1:1 id using "$data/other.dta"
drop _merge

* RIGHT:
merge 1:1 id using "$data/other.dta"
tabulate _merge
assert _merge == 3   // Or handle non-matches
drop _merge
```

**4. Confusing = and ==**
```stata
* WRONG (syntax error):
generate employed = 1 if status = 1

* RIGHT:
generate employed = 1 if status == 1
```

**5. Not checking for duplicates before merge**
```stata
duplicates report id
assert r(unique_value) == r(N)
merge 1:1 id using "$data/other.dta"
```

**6. Using `by:` without sorting**
```stata
* WRONG: Error if not sorted
by id: generate first = _n == 1

* RIGHT: bysort auto-sorts
bysort id: generate first = _n == 1
```

**7. Forgetting preserve/restore**
```stata
* WRONG: Original data lost after collapse
collapse (mean) income, by(state)

* RIGHT:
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
capture some_command
if _rc != 0 {
    display as error "Command failed: " _rc
    exit _rc
}
```

**10. Using egen when summarize suffices**
```stata
* Slower:
egen mean_income = mean(income)

* Faster:
summarize income
generate mean_income = r(mean)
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
* WRONG:
label variable income Annual income in USD

* RIGHT:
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

* BAD:
egen age_group=cut(age),at(18,25,35,45,55,65,100) label
```

### Team Setup File

```stata
* Each team member's root: reproot reads it from the project's reproot.yaml file
* and the computer's reproot-env.yaml file (see packages/repkit.md)
reproot, project("team_project") roots("project")

* Packages: read only from the project's ado folder, where they are pinned
repado using "${project}/code/ado"
foreach pkg in estout outreg2 reghdfe ftools {
    which `pkg'
}

set varabbrev off, permanently
```

### Shared Utility Functions

For winsorizing, do not write your own program: use `winsor2` (see `packages/winsor.md`; it takes no weights, so its cut-offs on survey data are unweighted), or compute the cut-offs with `_pctile`, which stores any percentile in `r(r1)`, `r(r2)`. `summarize, detail` stores only the 1st, 5th, 10th, 25th, 50th, 75th, 90th, 95th and 99th percentiles, so a program that reads another one, such as the 2nd, gets a missing value and sets every value to missing.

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
stata-mp -b do tests/run_tests.do && ! grep -qE "^r\([0-9]+\);" run_tests.log

# Search the log for pass/fail
grep -E "PASS|FAIL|error|r\\([0-9]+\\)" run_tests.log
```

### Tips

- **`clear all` at the top of the master do-file** — batch mode starts with a fresh Stata session, but `clear all` ensures no stale state from prior runs in the same session. Not in a do-file that the master calls: there it deletes the master's globals.
- **No `set more off`** — `more` is already off by default, in batch mode too, so the line is not needed.
- **Log files overwrite silently** — `analysis.do` always writes to `analysis.log` in the current directory. If you run multiple `.do` files, check the right log.
- **Working directory** — Stata's working directory is wherever you run the command from, not where the `.do` file lives. Run it from the project folder, or set the root with `reproot`; an absolute path breaks on another computer.
