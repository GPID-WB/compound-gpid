# Diagnostic Packages for Stata

## Overview

Use each diagnostic to investigate a specific model assumption. Record
the sample, statistic and reference distribution. A large p-value can
reflect low power. It does not certify the model or its standard errors.

## Installation

Use `stata-shared` for project copies of `bacondecomp`, `reghdfe`,
`xttest3`, `xtcsd` and `xtscc` as needed. The cross-sectional examples
below use built-in commands.

## Bacon Decomposition for TWFE DiD

In a balanced panel with staggered adoption, no covariates and a binary
treatment that stays on, the unit and time fixed effects estimate can be
reconstructed from two-group, two-period comparisons. Comparisons that
use already treated units as controls can be misleading when effects
evolve over time. The weights on these comparisons are distinct from
weights on individual treatment effects.

### Usage

Start from a complete panel with no singleton units. Run the examples
separately. Each `stub()` creates new variables.

```stata
xtset unit time
bacondecomp outcome treatment_var, ddetail stub(bacon_) ///
    gropt(title("Contributions by adoption group") ///
          xtitle("Weight") ytitle("Two-group estimate"))
```

### Workflow

With the tested version, `bacon_S` holds unnormalized weights. Divide by their sum before adding contributions. Compare the result with the original coefficient and inspect the share using earlier adopters as controls.

```stata
xtset unit time
assert inlist(treatment, 0, 1) & !missing(outcome)
by unit (time): assert treatment >= treatment[_n-1] if _n > 1
reghdfe outcome treatment, absorb(unit time) cluster(unit)
scalar twfe = _b[treatment]
bacondecomp outcome treatment, ddetail stub(bacon_)
quietly summarize bacon_S, meanonly
assert r(sum) > 0 & r(sum) < .
generate double share = bacon_S / r(sum)
generate double contribution = share * bacon_B
table bacon_cgroup, statistic(sum share) statistic(sum contribution)
quietly summarize contribution, meanonly
assert reldif(r(sum),twfe) < 1e-5
```

## Panel Data Heteroskedasticity: xttest3

The modified Wald test checks equality of error variances across units in a fixed effects regression.

```stata
xtset id year
xtreg y x1 x2, fe
xttest3
display "Group variance test p = " r(p)
```

### Choosing Standard Errors

For `xtreg, fe` the robust calculation clusters by the panel identifier. With `reghdfe`, specify the cluster explicitly when errors can be correlated within a unit.

```stata
xtset id year
xtreg y x1 x2, fe vce(robust)
scalar robust_se = _se[x1]
xtreg y x1 x2, fe vce(cluster id)
assert reldif(robust_se, _se[x1]) < 1e-7
reghdfe y x1 x2, absorb(id) vce(cluster id)
```

## Cross-Sectional Dependence: xtcsd

The Pesaran statistic uses correlations across units. Opposite signs can cancel. The absolute correlations help diagnose that possibility.

```stata
xtset id year
xtreg y x1 x2, fe
xtcsd, pesaran abs
return list
```

### Responses to Dependence

Year effects absorb common additive shifts. The second fit instead uses Driscoll–Kraay standard errors for a unit effects model. It relies on a sufficiently long time dimension. Choose `<lags>` for the serial dependence in the study.

```stata
xtset id year
reghdfe y x1 x2, absorb(id year) vce(cluster id)
xtscc y x1 x2, fe lag(<lags>)
```

## Serial Correlation: xtserial

For the Wooldridge test see the `xtserial` package documentation. If dependence within a unit is plausible, unit clustering can allow for that dependence when there are many independent units. Adding a lagged outcome would also change the model.

```stata
xtset id year
xtreg y x1 x2, fe vce(cluster id)
```

## Multicollinearity: VIF and collin

A variance inflation factor compares the precision of an individual slope with a design where that predictor is orthogonal to the others, under constant error variance. Review the uncertainty of the contrasts that matter for the study.

```stata
regress y x1 x2 x3 x4
estat vif
```

### Joint Tests

Correlated predictors may be jointly informative even when the individual slopes are imprecise. Dropping one can change the target coefficient.

```stata
regress y weight length turn displacement foreign
correlate weight displacement length if e(sample)
estat vif
testparm weight displacement
```

## Heteroskedasticity Tests: hettest and imtest

The first test uses fitted values and the second uses specified predictors. The White test uses a broader set of terms. Check the error assumptions for the chosen version of the test.

```stata
regress y x1 x2 x3
estat hettest
estat hettest x1 x2
estat hettest, fstat
estat imtest, white
```

### Remedies

For independent observations with unequal variances consider robust standard errors. For independent groups with dependence inside each group, cluster at that level. If using inverse variance weights, justify the variance model and verify strictly positive finite weights.

```stata
regress y x1 x2, vce(robust)
regress y x1 x2, vce(cluster group_var)
```

## Specification Tests: ovtest and linktest

### Ramsey RESET Test

The null concerns the added powers of fitted values or, with `rhs`, regressors. The test cannot identify a particular omitted variable.

```stata
regress y x1 x2 x3
estat ovtest
estat ovtest, rhs
```

### Link Test

Inspect the squared fitted value in the auxiliary regression. Evidence against a zero coefficient suggests investigating the functional form.

```stata
regress y x1 x2 x3
linktest
```

### Comparing Alternatives

Choose alternatives with a substantive rationale. Hold the dependent variable and sample fixed when comparing information criteria.

```stata
regress y c.x1 x2
generate byte used = e(sample)
estimates store baseline
regress y c.x1##c.x1 x2 if used
estimates store quadratic
regress y c.x1##c.x2 if used
estimates store interaction
estimates stats baseline quadratic interaction
```

## Complete Diagnostic Workflow: Cross-Sectional

Save each returned value before the next command replaces it. The final p-value is for the squared prediction.

```stata
regress y x1 x2 x3
estat hettest
scalar bp_p = r(p)
estat imtest, white
scalar white_p = r(p)
estat ovtest
scalar reset_p = r(p)
linktest
scalar link_p = 2*ttail(r(df), abs(r(t)))
assert !missing(bp_p, white_p, reset_p, link_p)
display "Variance tests = " bp_p " and " white_p
display "Specification tests = " reset_p " and " link_p
```

## Complete Diagnostic Workflow: Panel Data

`xtcsd` returns a signed statistic in `r(pesaran)`. Compute the two-sided probability from the normal distribution. A missing statistic should stop the calculation.

```stata
xtset id year
xtreg y x1 x2, fe
xttest3
scalar het_p = r(p)
xtreg y x1 x2, fe
xtcsd, pesaran abs
scalar cd = r(pesaran)
assert !missing(het_p, cd)
scalar csd_p = 2*normal(-abs(cd))
display "Equal variances p = " het_p
display "Cross-sectional independence p = " csd_p
```
