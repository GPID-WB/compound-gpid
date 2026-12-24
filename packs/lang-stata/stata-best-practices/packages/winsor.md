# Winsorizing in Stata: winsor and winsor2

## Overview

Winsorizing caps extreme values at specified percentiles rather than removing observations. Two packages are available:
- `winsor` - Basic command by Nicholas Cox (single variable at a time)
- `winsor2` - Enhanced version by Yujun Lian (multiple variables, by-group, replace option)

**Winsorizing vs. trimming:** Winsorizing replaces extremes with percentile values (preserves N). Trimming deletes extremes (reduces N).

---

## Installation

Install once, at the Stata prompt with `repado` active, never in a do-file (see `stata-shared`):

```stata
ssc install winsor
ssc install winsor2
help winsor
help winsor2
```

---

## winsor (Basic Command)

```stata
* Syntax
winsor varname [if] [in], gen(newvar) {p(#) | h(#)} [highonly | lowonly]

* Options:
*   gen()     - Name for new variable (required)
*   p(#)      - Fraction of the observations changed in each tail
*   h(#)      - Number of observations changed in each tail (a count, not a fraction)
*   highonly  - Change only the upper tail
*   lowonly   - Change only the lower tail
* Give p() or h(), not both. There is no option for the lower tail alone: one p() or h() applies to both tails.
```

`p()` sets the count h = integer part of p × n, where n is the number of non-missing values, and h must be at least 1. Choose a tail fraction with at least one observation per tail in the sample, or specify a count with `h()`. For different fractions in the two tails, run `winsor` twice, with `highonly` and then `lowonly`.

### Examples

```stata
sysuse auto, clear

* Symmetric: use a count in each tail
winsor price, gen(price_by_count) h(<tail_count>)

* Symmetric: use the same fraction in each tail
winsor price, gen(price_w) p(<tail_fraction>)

* Asymmetric cutoffs: cap the upper tail, then cap the lower tail
winsor price, gen(price_hi) p(<upper_tail_fraction>) highonly
winsor price_hi, gen(price_asym) p(<lower_tail_fraction>) lowonly

* Only upper tail
winsor price, gen(price_upper) p(<upper_tail_fraction>) highonly

* Only lower tail
winsor price, gen(price_lower) p(<lower_tail_fraction>) lowonly

* A count instead of a fraction
winsor price, gen(price_capped) h(<tail_count>)
```

**Limitation:** Only handles one variable at a time. Use a loop for multiple:

```stata
local varlist "price mpg weight length"
foreach var of local varlist {
    winsor `var', gen(`var'_w) p(<tail_fraction>)
}
```

---

## winsor2 (Enhanced Command)

```stata
* Syntax
winsor2 varlist [if] [in] [, options]

* Key options:
*   cuts(# #)    - Lower and upper percentile cutoffs (default: 1 and 99, which the user may change)
*   suffix(str)  - Suffix for new variables (default: _w)
*   replace      - Overwrite original variables (destructive!)
*   trim         - Trim (delete) instead of winsorize
*   by(varlist)  - Winsorize within groups
*   label        - Add labels to new variables
```

### Basic Usage

```stata
sysuse auto, clear

* Single variable
winsor2 price, cuts(<lower_percentile> <upper_percentile>) suffix(_w)

* Multiple variables at once
winsor2 price mpg weight, cuts(<lower_percentile> <upper_percentile>) suffix(_wins)

* Variable range
winsor2 price-trunk, cuts(<lower_percentile> <upper_percentile>) suffix(_range)

* Replace original (use with caution)
preserve
winsor2 price mpg weight, cuts(<lower_percentile> <upper_percentile>) replace
restore
```

**Weights:** neither `winsor` nor `winsor2` takes weights (their `syntax` lines have none), so the cut-offs are unweighted percentiles of the sample. On survey data with sampling weights, the weighted percentiles differ. Compute them with `_pctile x [pweight = w], p(<lower_percentile> <upper_percentile>)`, which takes weights, and cap the values with `replace` at `r(r1)` and `r(r2)`. Report which cut-offs you used.

### By-Group Winsorizing

When groups have different distributions, winsorize within groups:

```stata
sysuse auto, clear

* By a single grouping variable
winsor2 price, cuts(<lower_percentile> <upper_percentile>) suffix(_bygroup) by(foreign)

* Panel data: by firm
webuse grunfeld, clear
winsor2 invest, cuts(<lower_percentile> <upper_percentile>) suffix(_w) by(company)

* By industry-year (common in finance research)
* egen industry_year = group(industry year)
* winsor2 roa roe leverage, cuts(<lower_percentile> <upper_percentile>) suffix(_w) by(industry_year)
```

### Trimming with winsor2

```stata
* trim option deletes observations instead of capping
winsor2 price, cuts(<lower_percentile> <upper_percentile>) trim
* WARNING: This drops observations, reducing N
```

---

## Replace vs. Suffix

```stata
* suffix (safer -- keeps original)
winsor2 price mpg, cuts(<lower_percentile> <upper_percentile>) suffix(_w)
* Creates price_w, mpg_w; originals unchanged

* replace (destructive -- overwrites original)
preserve
winsor2 price mpg, cuts(<lower_percentile> <upper_percentile>) replace
* Original values are gone
restore
```

**Best practice:** Use `suffix()` and keep originals for robustness checks. If you must use `replace`, wrap in `preserve`/`restore` or back up data first.

---

## Choosing Percentiles

Choose the lower and upper percentiles for your sample and record why you used them. In a small sample, check how many observations the cutoffs affect and consider robust or quantile regression.

---

## Quality Control After Winsorizing

```stata
winsor2 roa, cuts(<lower_percentile> <upper_percentile>) suffix(_w)

* Check how many observations changed
gen changed = (roa != roa_w)
tab changed
* Compare the share changed with the two tail shares you chose

* Verify percentile boundaries
_pctile roa, p(<lower_percentile> <upper_percentile>)
summarize roa_w
* Check the minimum and maximum against your chosen percentiles

* Visual check
scatter roa_w roa
* Should see diagonal line with horizontal flats at tails
```

---

## Workflow: Order of Operations

```stata
* CORRECT order:
use firm_data, clear

* 1. Construct variables
gen roa = net_income / total_assets

* 2. Apply sample restrictions
drop if total_assets < 10
keep if year >= 2000

* 3. Winsorize within final sample
winsor2 roa leverage, cuts(<lower_percentile> <upper_percentile>) suffix(_w)

* 4. Run analysis
regress y roa_w leverage_w
```

**Important:** Winsorize AFTER sample restrictions so percentiles are based on the observations actually used in analysis.

---

## Robustness: Comparing Outlier Treatments

```stata
sysuse auto, clear
estimates clear

* No treatment
regress mpg price weight
estimates store m1

* First pair of cutoffs
winsor2 price weight, cuts(<lower_percentile_1> <upper_percentile_1>) suffix(_w1)
regress mpg price_w1 weight_w1
estimates store m2

* Second pair of cutoffs
winsor2 price weight, cuts(<lower_percentile_2> <upper_percentile_2>) suffix(_w2)
regress mpg price_w2 weight_w2
estimates store m3

* Log transformation
gen log_price = log(price)
gen log_weight = log(weight)
regress mpg log_price log_weight
estimates store m4

* Robust regression
rreg mpg price weight
estimates store m5

esttab m1 m2 m3 m4 m5, ///
    mtitles("Original" "First cutoffs" "Second cutoffs" "Log" "Robust") ///
    b(3) se(3) r2 star(* <one_star_p> ** <two_star_p> *** <three_star_p>)
```

---

## Quick Reference

```stata
* Installed once, interactively, into repado (see stata-shared): winsor winsor2

* winsor: single variable, fraction-based
winsor price, gen(price_w) p(<tail_fraction>)  // Same fraction in each tail
winsor price, gen(price_count) h(<tail_count>)  // Same count in each tail
winsor price, gen(price_upper) p(<upper_tail_fraction>) highonly

* winsor2: multiple variables, percentile-based
winsor2 price mpg weight, cuts(<lower_percentile> <upper_percentile>) suffix(_w)
winsor2 price mpg weight, cuts(<lower_percentile> <upper_percentile>) replace
winsor2 roa roe, cuts(<lower_percentile> <upper_percentile>) suffix(_w) by(industry)
winsor2 price, cuts(<lower_percentile> <upper_percentile>) trim               // Trim instead

* Related commands
help _pctile   // Percentiles, with weights if needed
help rreg      // Robust regression (alternative to winsorizing)
help qreg      // Quantile regression (alternative)
```

### When NOT to Winsorize

- Extreme values are your research focus (e.g., fraud detection, tail risk)
- Samples too small for the chosen cutoffs
- Outliers are clearly data errors (fix or delete instead)
- Theory predicts heavy tails (e.g., income, firm size -- use log transform)
- Distribution is already well-behaved (check with `summarize, detail`)
