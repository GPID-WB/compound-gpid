# Result Verification in Stata

Verify model outputs immediately after estimation. Assertions on coefficients, significance, and diagnostics catch specification errors before they propagate to tables and reports.

## Coefficient Sign and Magnitude

Access stored estimation results via `_b[]` and `_se[]`:

```stata
regress log_welfare log_income i.urban [aw=weight]

* Assert income elasticity is positive
assert _b[log_income] > 0

* Assert elasticity is in a plausible range (0 to 2)
assert _b[log_income] < 2.0

* Assert urban coefficient is positive (urban premium exists)
assert !missing(_b[1.urban]) & _b[1.urban] > 0
```

For complex specifications, store coefficients in locals for readable assertions:

```stata
local b_elast = _b[log_income]
local se_elast = _se[log_income]

assert `b_elast' > 0
assert `b_elast' < 2.0
assert `se_elast' < 0.5    // standard error not unreasonably large
```

## Precision-Aware Comparison with `reldif`

Never use `==` to compare floating-point results. Use `reldif()` for relative difference or `abs()` for absolute tolerance:

```stata
* reldif(a, b) = |a - b| / (|b| + 1)
* Close to 0 means a ≈ b

* Assert estimate matches cached value within a scaled tolerance
assert reldif(_b[treatment], 0.0342) < 1e-6

* Absolute tolerance for near-zero values
assert abs(_b[treatment] - 0.0342) < 0.0001
```

Use `reldif` when the expected value is well away from zero. Near zero, `reldif` acts as an absolute difference, since it divides by `|b| + 1`, which is then close to 1; use `abs()` with a tolerance you choose when that is what you mean.

## Statistical Significance Checks

Use the `test` command and inspect `r(p)` for p-values:

```stata
regress outcome treatment controls
test treatment = 0
assert !missing(r(p))
display "Test p-value: " r(p)
// Compare with <significance_level> only for a pre-specified test.
```

Use `lincom` for linear combinations. Use `testnl` for nonlinear restrictions.

## Model Diagnostic Assertions

```stata
regress outcome treatment controls [aw=weight]

* Assert observation count is within expected range
assert e(N) >= 1000
* Note: exact equality (e(N) == _N) fires for any missing covariate via listwise deletion — a
* normal Stata behavior, not a bug. Assert a minimum retention rate instead:
assert e(N) >= _N * <minimum_retention_share>    // Minimum share retained after listwise deletion

* Assert R-squared is plausible (not suspiciously perfect)
assert e(r2) > <minimum_r2>
assert e(r2) < <maximum_r2>

* Check the model test at the chosen significance level
assert Ftail(e(df_m), e(df_r), e(F)) < <significance_level>
```

## Cross-Specification Stability

Run multiple specifications and assert coefficient stability:

```stata
keep if !missing(outcome,treatment,controls,district)
* Specification 1: basic
regress outcome treatment
local b1 = _b[treatment]

* Specification 2: with controls
regress outcome treatment controls
local b2 = _b[treatment]

* Specification 3: clustered SE
regress outcome treatment controls, vce(cluster district)
local b3 = _b[treatment]

* Set and document the acceptance tolerance for this estimate.
assert reldif(`b1', `b2') < <tolerance>
assert reldif(`b2', `b3') < 1e-8    // Same point estimate, allowing for rounding
```

## FGT Poverty Index Checks

FGT indices must satisfy mathematical properties:

```stata
assert !missing(welfare,weight) & welfare>=0 & weight>0
* Requires povdeco (SSC), which returns r(fgt0), r(fgt1) and r(fgt2).
* The poverty command (SSC) sets no r() results: checks on it compare missing values and pass.
* <lower_line>: <ppp_year> PPP dollars per person per day
povdeco welfare [aw=weight], pline(<lower_line>)
local fgt0 = r(fgt0)
local fgt1 = r(fgt1)
local fgt2 = r(fgt2)

* Assert each result is there: check before comparing the indices
assert !missing(`fgt0', `fgt1', `fgt2')

* Assert FGT0 (headcount) is a proportion
assert inrange(`fgt0', 0, 1)

* Assert FGT1 (poverty gap) ≤ FGT0 (true when no welfare is negative)
assert `fgt1' <= `fgt0'

* Assert FGT2 (squared gap) ≤ FGT1 (true when no welfare is negative)
assert `fgt2' <= `fgt1'

* Assert monotonicity: higher line → higher headcount
* <upper_line>, above <lower_line>: <ppp_year> PPP dollars per person per day
povdeco welfare [aw=weight], pline(<upper_line>)
assert !missing(r(fgt0))
assert r(fgt0) >= `fgt0'
```

## Checking Scalar Results from Stored Returns

Save results before another command replaces them. Estimation results generally survive descriptive commands.

```stata
* Capture result before it is overwritten
summarize welfare [aw=weight]
local mean_welfare = r(mean)
local sd_welfare = r(sd)

* Run next command
count

* Now assert on stored locals (not r() which has changed)
assert `mean_welfare' > 0
assert !missing(`sd_welfare') & `sd_welfare' > 0
assert `mean_welfare' < `sd_welfare' * 10    // mean within 10 SDs
```

## Regression Table Spot-Checks

Store each model immediately after fitting it. Compare the same coefficient across models.

```stata
regress outcome treatment controls
estimates store spec1
regress outcome treatment controls, vce(robust)
estimates store spec2
estimates restore spec1
local b_spec1 = _b[treatment]
estimates restore spec2
assert reldif(`b_spec1', _b[treatment]) < 1e-8
```
