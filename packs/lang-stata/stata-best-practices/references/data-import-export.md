# Data Import and Export

## File Format Summary

| Format | Import Command | Export Command |
|--------|---------------|----------------|
| Stata (.dta) | `use` | `save` |
| CSV/TXT | `import delimited` | `export delimited` |
| Excel | `import excel` | `export excel` |
| dBASE | `import dbase` | `export dbase` |
| ODBC | `odbc load` | `odbc insert` |
| SAS XPORT | `import sasxport5` | `export sasxport5` |
| SPSS (.sav) | `import spss` | `export spss` |
| SAS (.sas7bdat) | `import sas` | none |
| Parquet | `import parquet` | none |

---

## Import Delimited Files

### Key Options
- `delimiter("char")` / `delimiter(tab)`: Specify delimiter
- `varnames(#)` / `varnames(nonames)`: Row with variable names
- `clear`: Replace data in memory
- `case(preserve|lower|upper)`: Variable name case
- `encoding("UTF-8")`: Character encoding
- `rowrange([start][:end])`: Import specific rows
- `colrange([start][:end])`: Import specific columns
- `numericcols(numlist)` / `stringcols(numlist)`: Force column types

### Examples
```stata
import delimited "data.csv", clear
import delimited "data.txt", delimiter(tab) clear
import delimited "data.csv", delimiter(";") clear          // European datasets
import delimited "data.csv", varnames(1) rowrange(2:1000) case(preserve) clear
import delimited "data.csv", stringcols(1 3 5) clear
import delimited "data.csv", encoding("UTF-8") clear
import delimited "data.csv", varnames(nonames) clear
```

---

## Import Excel Files

### Key Options
- `sheet("sheetname")`: Specify worksheet
- `cellrange([start][:end])`: Import specific cell range
- `firstrow`: First row as variable names
- `allstring`: Import all data as strings (useful for mixed types)

### Examples
```stata
import excel "data.xlsx", firstrow clear
import excel "workbook.xlsx", sheet("Sales_2023") firstrow clear
import excel "data.xlsx", sheet("Data") cellrange(A1:E10) firstrow clear

// Import all as strings then convert
import excel "data.xlsx", firstrow allstring clear
destring var1 var2, replace

// Describe Excel file before importing
import excel "workbook.xlsx", describe
```

---

## Use and Save Commands

```stata
// Load entire dataset
use "data/mydata.dta", clear

// Load specific variables
use id name age income using "data/mydata.dta", clear

// Load subset of observations
use "data/mydata.dta" if age > 18 & !missing(age), clear

// Describe file without loading
describe using "data/mydata.dta"

// Save
save "output/subset.dta", replace

// Save in older format for compatibility
saveold "output/subset_v13.dta", replace version(13)

// Preserve and restore
preserve
    keep if year == 2020
    summarize
restore
```

---

## Export Commands

### Export Delimited
```stata
export delimited using "output/data.csv", replace
export delimited using "output/data.txt", delimiter(tab) replace
export delimited id name income using "output/subset.csv", replace
export delimited using "output/data.csv", nolabel replace     // Values instead of labels
export delimited using "output/data.csv", quote replace        // Quote strings
```

### Export Excel
```stata
export excel using "output/data.xlsx", firstrow(variables) replace
export excel using "output/data.xlsx", firstrow(varlabels) replace
export excel using "output/data.xlsx", sheet("Results") firstrow(variables) replace
export excel using "output/data.xlsx", sheet("Data") cell(B2) firstrow(variables) replace

// Add sheet to existing workbook
export excel using "output/data.xlsx", sheet("NewData", replace) firstrow(variables)
```

---

## ODBC and SQL Database Connections

See `help odbc` for connections configured on the local machine.

---

## Web Data Import

Save a dated source copy once and read it locally.

Do not read a web address in the do-file that makes your results: the file behind it can change, or vanish. Download it once, outside the analysis run (for example with `copy` at the console), keep the copy in the project as a snapshot, and write down its source address and the day you downloaded it. The do-file then reads the snapshot.

---

## Common Data Import Issues and Solutions

### Variables Imported as Wrong Type
```stata
import delimited "data.csv", stringcols(1) clear
confirm string variable id
```

### Character Encoding Problems
```stata
// Choose the source file’s actual encoding.
import delimited "data.csv", encoding("UTF-8") clear
```

### Leading Zeros Dropped (e.g., ID "00123" becomes "123")
```stata
import delimited "codes.csv", stringcols(1) clear
assert strlen(id) == 5    // for a five-byte key
```

### Dates Imported as Strings
```stata
gen date_var = date(string_date, "YMD")
assert !missing(date_var) if string_date!=""
format date_var %td
```

Store date-times as `double`: a `float` holds about 7 digits, so a `clock()` value stored as float loses seconds. The same holds for IDs above 16,777,216 and for money: use `generate double` (or `long` for whole numbers), or `set type double` at the top of the do-file, and run `isid` after building any key.

### Excel Merged Cells
```stata
// Only if blanks below each heading mean the same group
import excel "data.xlsx", firstrow allstring clear
replace name = name[_n-1] if missing(name) & _n>1
```

### Large Files
```stata
import delimited "data.csv", rowrange(1:100000) clear
```

### Missing Values Coded as Strings
```stata
// Apply only to known numeric fields with these missing codes.
foreach var of varlist var1 var2 {
    replace `var' = "" if inlist(`var', "NA", "N/A", ".", "missing", "-999")
}
destring var1 var2, replace
confirm numeric variable var1 var2
```

### Variable Names with Spaces/Special Characters

Check imported names with `describe` before renaming them.

### Corrupted or Incomplete Files
```stata
import delimited "data.csv", clear bindquote(strict)
import delimited "data.csv", rowrange(1:1000) clear  // Try importing in chunks
```

---

## Post-Import Diagnostic Commands

```stata
describe                  // Variable types and labels
summarize                 // Summary statistics
codebook, compact         // Detailed variable info
count                     // Number of observations
misstable summarize       // Missing value patterns
duplicates report id      // Check for duplicates
```

## Built-in Import of Other Formats

SPSS, SAS and Parquet files need no community command: `import spss`, `import sas` and `import parquet` are built in, and `use` reads datasets saved by older Stata releases.

For JSON, the community command `jsonio` is installed once, at the console, into the project's ado folder that `repado` sets; never with `ssc install` inside a do-file.
