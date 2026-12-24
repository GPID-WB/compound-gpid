# Winsorizing in Stata: winsor and winsor2

## Choose a rule

Capping replaces extreme values with boundary values. Trimming with `winsor2` sets extreme values to missing in the output column. It keeps the rows. Record the rule and the estimation sample before looking at results.

Install `winsor` and `winsor2` once from SSC in the project package folder. See `stata-shared`.

## winsor

For each tail, `h()` gives a count and `p()` gives a fraction. The command rounds the fraction times the nonmissing count down to a whole number. That count must be positive and less than half the sample. Ties at the boundary may leave some values unchanged.

### Examples

```stata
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

## winsor2

Supply percentiles on a scale of 0 to 100. If a percentile falls between two observations, the cap can differ from the value selected by `winsor`. Store values as doubles before capping so a fractional cutoff can be retained.

### Basic Usage

```stata
* Single variable
winsor2 price, cuts(<lower_percentile> <upper_percentile>) suffix(_w)

* Multiple variables at once
winsor2 price mpg weight, cuts(<lower_percentile> <upper_percentile>) suffix(_wins)

* Name the variables explicitly
winsor2 price mpg, cuts(<lower_percentile> <upper_percentile>) suffix(_range)

* Replace original (use with caution)
preserve
winsor2 price mpg weight, cuts(<lower_percentile> <upper_percentile>) replace
restore
```

**Weights:** neither `winsor` nor `winsor2` takes weights (their `syntax` lines have none), so the cut-offs are unweighted percentiles of the sample. On survey data with sampling weights, the weighted percentiles can differ. Compute them with `_pctile x [pweight = w], p(<lower_percentile> <upper_percentile>)`, which takes weights, and save both cutoffs before capping nonmissing values. Report which cut-offs you used.

### By-Group Winsorizing

Use separate cutoffs only when the study calls for them. Check group sizes first.

```stata
* By a single grouping variable
winsor2 price, cuts(<lower_percentile> <upper_percentile>) suffix(_bygroup) by(foreign)

```

### Trimming with winsor2

```stata
local rows = _N
winsor2 price, cuts(<lower_percentile> <upper_percentile>) trim suffix(_trim)
assert _N == `rows'
count if !missing(price) & missing(price_trim)
```

---

## Choosing Percentiles

Choose the lower and upper percentiles for your sample and record why you used them. In a small sample, check how many observations the cutoffs affect and consider robust or quantile regression.

---

## Quality Control After Winsorizing

```stata
winsor2 roa, cuts(<lower_percentile> <upper_percentile>) suffix(_w)

* Check how many observations changed
gen changed = (roa != roa_w) if !missing(roa)
tab changed
* Compare the share changed with the two tail shares you chose

* Verify percentile boundaries
_pctile roa, p(<lower_percentile> <upper_percentile>)
local low = r(r1)
local high = r(r2)
assert inrange(roa_w, `low', `high') if !missing(roa)

* Visual check
scatter roa_w roa
* Should see diagonal line with horizontal flats at tails
```

---

## Workflow: Order of Operations

```stata
* CORRECT order:
assert !missing(net_income, total_assets, year, leverage, y)

* 1. Construct variables
gen double roa = net_income / total_assets

* 2. Apply sample restrictions
drop if total_assets < 10
keep if year >= 2000 & year < .

* 3. Winsorize within final sample
winsor2 roa leverage, cuts(<lower_percentile> <upper_percentile>) suffix(_w)

* 4. Run analysis
regress y roa_w leverage_w
```

**Important:** Winsorize AFTER sample restrictions so percentiles are based on the observations actually used in analysis.

---

## Robustness: Comparing Outlier Treatments

```stata
* This comparison needs esttab from estout. Use the same positive sample.
assert !missing(mpg, price, weight) & price > 0 & weight > 0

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

### When NOT to Winsorize

- Extreme values are your research focus (e.g., fraud detection, tail risk)
- Samples too small for the chosen cutoffs
- Outliers are clearly data errors (fix or delete instead)
- The model needs the full tails of the distribution
- Distribution is already well-behaved (check with `summarize, detail`)
