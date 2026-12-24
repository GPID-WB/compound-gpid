# Advanced Stata Programming

## Syntax Parsing

### Complete Syntax Specification

```stata
program define advanced_syntax_demo
    version 19
    syntax varlist(min=1 max=5 numeric) [if] [in] ///
        [, Level(cilevel) GENerate(name)]
    marksample touse
    if "`generate'" != "" generate byte `generate' = `touse'
    mean `varlist' if `touse', level(`level')
end
```

See `help syntax` for optional variable lists.

### Option Types

```stata
program define check_reps
    version 19
    syntax [, Reps(integer 1000)]
    if `reps' < 100 error 198
end
check_reps, reps(250)
```

### Passthru Options

Pass options directly to sub-commands:

```stata
program define regression_wrapper
    version 19
    syntax varlist [if] [in] [, VCE(passthru) Level(passthru) *]
    gettoken depvar indepvars : varlist
    regress `depvar' `indepvars' `if' `in', `vce' `level' `options'
end
```

### Mutually Exclusive Options

```stata
local optcount = 0
foreach opt in mean median sum count {
    if "``opt''" != "" local ++optcount
}
if `optcount' > 1 {
    display as error "mean, median, sum, count are mutually exclusive"
    exit 184
}
```

---

## gettoken and tokenize

### gettoken: Extract Tokens One at a Time

```stata
// Separate dependent from independent variables
gettoken depvar indepvars : varlist

// Custom delimiter
local mystring "one,two,three"
gettoken first rest : mystring, parse(",")
// first = "one", rest = ",two,three"
```

### tokenize: Split into Numbered Macros

```stata
tokenize `mystring'
display "`1'"  "`2'"  "`3'"

// Count tokens
local i = 1
while "``i''" != "" {
    local ++i
}
local ntokens = `i' - 1

// Processing variable pairs
tokenize `pairlist'
local i = 1
while "``i''" != "" {
    local var1 "``i''"
    local i = `i' + 1
    local var2 "``i''"
    local i = `i' + 1
    correlate `var1' `var2'
}
```

---

## Matrix Programming

### Matrix Basics

```stata
matrix A = (4, 1, 1 \ 1, 3, 1 \ 1, 1, 2)
matrix accum R = price mpg weight       // From variables
matrix I = I(3)                         // Identity
matrix Z = J(3, 4, 0)                  // Zeros

// Operations
matrix D = B + C
matrix E = B * C'                       // Multiply
matrix F = 2 * B                        // Scalar multiply

// Functions
matrix B = A'                           // Transpose
matrix Ainv = syminv(A)                 // Symmetric inverse
matrix d = vecdiag(A)                   // Diagonal
matrix symeigen X L = A                 // Eigendecomposition
```

### Custom OLS via Matrices

```stata
program define matrix_ols, rclass
    version 19
    syntax varlist(min=2 numeric)
    marksample touse
    gettoken depvar indepvars : varlist
    tempname X y XX Xy b V

    mkmat `indepvars' if `touse', matrix(`X')
    mkmat `depvar' if `touse', matrix(`y')
    local n = rowsof(`X')
    matrix ones = J(`n', 1, 1)
    matrix `X' = ones, `X'

    matrix `XX' = `X'' * `X'
    matrix `V' = syminv(`XX')
    if `n' <= colsof(`X') | diag0cnt(`V') error 459
    matrix `Xy' = `X'' * `y'
    matrix `b' = syminv(`XX') * `Xy'

    matrix yhat = `X' * `b'
    matrix e = `y' - yhat
    matrix e2 = e' * e
    local s2 = e2[1,1] / (`n' - colsof(`X'))
    matrix `V' = `s2' * syminv(`XX')

    return matrix b = `b'
    return matrix V = `V'
    return scalar N = `n'
end
```

### Accessing Estimation Results

```stata
regress price mpg weight foreign
matrix b = e(b)
matrix V = e(V)

// Custom Wald test
matrix R = (0, 1, 0, 0)
matrix RVR = R * V * R'
matrix wald = (R * b' - 0)' * syminv(RVR) * (R * b' - 0)
```

---

## Program Properties and Byable Programs

See `help program` for result classes.

### Byable Programs

```stata
program define simple_byable, byable(recall)
    version 19
    syntax varlist [if] [in]
    marksample touse
    summarize `varlist' if `touse'
end

sysuse auto, clear
by foreign: simple_byable price mpg
```

**`byable(recall)`** re-runs the program for each by-group. **`byable(onecall)`** runs once with access to `_by()`, `_byindex()`, `_bylastcall()`.

---

## Class Programming

See `help class` for class definitions.

---

## Dialog Programming

See `help dialog_programming` for dialog files.

### Dialog Controls

- `TEXT`, `EDIT`, `CHECKBOX`, `RADIO`, `COMBOBOX`, `LISTBOX`
- `VARNAME` (single), `VARLIST` (multiple), `FILE`, `SPINNER`, `BUTTON`

---

## Debugging

### assert and confirm

```stata
assert !missing(price, mpg, weight) & price>0
isid make
confirm numeric variable price
confirm new variable newvar
```

### trace

```stata
set trace on
set tracedepth 2                        // Limit depth
myprogram price mpg weight
set trace off
```

### Debug Levels Pattern

```stata
program define myprogram, rclass
    syntax varlist [, Debug Level(integer 0)]
    marksample touse

    if "`debug'" != "" | `level' > 0 {
        display "Debug: Variables = `varlist'"
        quietly count if `touse'
        display "Debug: N = " r(N)
    }
    // ... computation ...
end
```

---

## Error Handling

### Common Error Codes

| Code | Meaning |
|------|---------|
| 7 | `'...' found where ... expected` (e.g. `confirm number` on a non-number) |
| 109 | Type mismatch |
| 111 | Variable not found |
| 198 | Invalid syntax |
| 601 | File not found |
| 602 | File already exists |
| 2000 | No observations |

### Custom Error Messages

```stata
if !inrange(`threshold', 0, 1) {
    display as error "threshold() must be between 0 and 1"
    exit 198
}
```

### try-catch Pattern

```stata
capture noisily {
    foreach v of local varlist {
        assert !missing(`v')
    }
    summarize `varlist', detail
}
if _rc exit _rc
```

---

## Version Control

```stata
program define myprogram
    version 19
    syntax varlist(numeric)
    tabstat `varlist', statistics(mean sd)
end
```

### Version History Convention

```stata
*! version 2.1.0  23Nov2024
*! version 2.0.0  15Oct2024 - Added matrix support
*! version 1.0.0  10Aug2024 - Initial release
```

---

## Professional Program Template

```stata
program define profstats, rclass byable(recall)
    version 19
    syntax varname(numeric) [if] [in]
    marksample touse
    quietly summarize `varlist' if `touse'
    if r(N)==0 error 2000
    return scalar N = r(N)
    return scalar mean = r(mean)
end
profstats price
return list
```

See `help smcl` for formatting help files.

See `help net` for package structure.

