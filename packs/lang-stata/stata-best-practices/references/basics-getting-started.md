# Stata Basics: Getting Started Guide

## Basic Command Syntax

Start with the command, then its variables, qualifiers and options.

### Key Syntax Rules

1. **Case matters** for commands and variable names. Use `summarize` in lower case.
```stata
summarize age    // Age would name a different variable
```

2. **Abbreviations** - Most commands can be abbreviated
   ```stata
   summarize age    // Full command
   sum age          // Abbreviated version
   ```

3. **Variable lists** can use wildcards and ranges
   ```stata
   describe age-income     // Variables from age to income
   describe age*           // All variables starting with "age"
   ```

4. **Comments**
   ```stata
   * This is a comment line
   summarize age  // Inline comment
   /* Multi-line comment */
   ```

5. **Line continuation** using `///`
   ```stata
   regress income age education ///
           experience gender
   ```

### if and in Qualifiers

```stata
summarize income if age > 30 & !missing(age)
summarize income in 1/10  // First 10 observations
summarize income in 20/50 // Observations 20 through 50
```

---

## Data Types and Structures

### Numeric Storage Types

See `variables-operators.md` for storage ranges.

### String Variables

Use `str1` through `str2045` for fixed widths in bytes, or `strL` for long text.

### Variable Labels and Value Labels
```stata
label variable age "Age in years"
label define yesno 0 "No" 1 "Yes"
label values married yesno
```

### Dataset Structure
- **One dataset in memory** at a time (by default)
- **Rectangular format**: All observations have values (or missing) for all variables

---

## Essential Commands

### Data Input/Output
```stata
use "mydata.dta", clear
use age income using "mydata", clear  // Load specific variables
save "subset.dta", replace
import excel "data.xlsx", firstrow clear
import delimited "data.csv", clear
export excel using "output.xlsx", firstrow(variables) replace
export delimited using "output.csv", replace
```

### Data Exploration
```stata
describe                      // All variables
describe, short               // Brief summary
summarize                     // All numeric variables
summarize age, detail         // Detailed stats (percentiles, etc.)
codebook, compact             // Compact variable info
tabulate gender               // One-way frequency table
tab gender married, row col   // Two-way cross-tabulation
```

`list` and `browse` show rows of the data. Use them at the console only, never in a do-file or a log you share or commit.

### Data Modification
```stata
replace age = . if age < 0
generate age_squared = age^2
generate high_income = (income > 50000) if !missing(income)  // missing counts as larger than any number
replace income = income * 1.03
rename oldname newname
rename (old1 old2) (new1 new2)      // Multiple renames
drop age_squared                            // Drop a variable
drop if income < 0                  // Drop observations
keep age income education           // Keep only these variables
keep if age >= 18 & !missing(age)
assert age>=0 if !missing(age)
gen byte age_group = 1 + (age>=18) + (age>=65) if !missing(age)
label define age_band 1 "Child" 2 "Adult" 3 "Senior"
label values age_group age_band
sort age
gsort -age                          // Descending order
```

### Data Management
```stata
version 19
use "newdata.dta"
merge 1:1 id using "otherdata.dta", assert(match) nogenerate     // every row must match
merge m:1 country using "countrydata.dta", assert(match using)   // every row finds its country
count if _merge == 2                // countries with no row here: report them, then drop
drop if _merge == 2
drop _merge

compress                     // Optimize storage types
```

### Analysis Commands
```stata
correlate age income education
pwcorr age income education, star(<significance_level>)
regress income age education experience
ttest income, by(gender)
```

### System and File Management
```stata
version 19
cd "/path/to/project"
pwd
dir *.dta
log using "analysis.log", replace
log close
```

---

## Working Directory Management

```stata
pwd                          // Print working directory
cd "/path/to/project"        // Change directory
cd ..                        // Go up one directory
dir *.dta                    // List Stata datasets
```

**Best Practice**: Use global macros for project paths:
```stata
global projdir "/path/to/project"
cd "$projdir"
use "$projdir/data/mydata.dta"
```

Recommended project structure:
```
MyProject/
├── data/          (raw data)
├── dofiles/       (analysis scripts)
├── results/       (output datasets)
├── logs/          (log files)
└── graphs/        (figures)
```

---

## Getting Help

```stata
help summarize
```

Install a community command once, at the console, into the project's own ado folder that `repado` sets, and record the versions with `repadolog` (see [repkit](../packages/repkit.md)). Never install or update packages inside a do-file, and do not update every package at once with `adoupdate`: the results would change with the day the code runs.

---

## Common Pitfalls

### Not Using `clear` Before Loading Data
```stata
use "newdata.dta", clear    // Include clear to avoid errors
```

### Confusing = and ==
```stata
generate male = (gender == 1) if !missing(gender)     // Correct (= assigns, == compares)
```

### Ignoring Missing Values
```stata
* Missing values are treated as very large positive numbers
summarize age if !missing(age)  // Exclude missing
```

### Preserving Original Data
```stata
preserve
keep if age < 18
count
restore
```

### Missing Value Codes
| Code | Meaning |
|------|---------|
| `.` | Generic missing |
| `.a` to `.z` | Extended missing (26 types) |
| `""` | String missing |

### Symbols Reference
| Symbol | Meaning |
|----------|---------|
| `==` | Equal |
| `!=` or `~=` | Not equal |
| `>`, `<`, `>=`, `<=` | Comparisons |
| `&` | And |
| `\|` | Or |
| `!` | Not |
| `+`, `-`, `*`, `/`, `^` | Arithmetic |
