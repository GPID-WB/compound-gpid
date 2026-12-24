# reghdfe: High-Dimensional Fixed Effects Regression

## Overview

For a linear model with firm and year effects, `reghdfe` removes both
sets of effects from the variables before fitting the slopes. A predictor
must retain variation after that removal.

## Installation

Follow `stata-shared` for project copies of `reghdfe` and `ftools`.
For instrumental variables add `ivreghdfe`, `ivreg2` and `ranktest`.
Run examples individually unless a previous fit is specified.

## Basic Syntax and Usage

Adding year effects controls for common year shifts. Changing the variance
calculation on the same sample leaves the slopes unchanged. Check the
number of observations. By default the command iteratively removes rows
that are alone in a fixed effect category.

```stata
// Single fixed effect
reghdfe ln_wage tenure ttl_exp, absorb(idcode)

// Two fixed effects
reghdfe ln_wage tenure ttl_exp, absorb(idcode year)

// With clustered standard errors
reghdfe ln_wage tenure ttl_exp, absorb(idcode year) vce(cluster idcode)
```

## Multiple Fixed Effects

### Two-Way, Three-Way, and Beyond

```stata
// Two-way (most common panel specification)
reghdfe log_sales marketing R_and_D, absorb(firm_id year)

// Three-way (AKM-style matched employer-employee)
reghdfe log_wage experience, absorb(worker_id firm_id year)

// Four-way
reghdfe log_exports tariff, absorb(industry country year product)
```

### Interacted Fixed Effects

```stata
// Policy must vary within region and year cells
reghdfe employment policy, absorb(region_id#year)

// Firm intercepts and firm-specific trends
reghdfe sales marketing, absorb(firm_id##c.year)

// Education must vary within workers after industry-year adjustment
reghdfe log_wage education, absorb(worker_id industry#year)
```

### Diagnostics

```stata
reghdfe log_wage experience, absorb(worker_id firm_id year) verbose(3)
```

## Clustered Standard Errors

`vce(cluster firm_id year)` allows dependence within firms and within years. Clustering on the interaction would instead group observations in the same firm and year. Check the number of independent groups along each dimension.

```stata
// Single-way
reghdfe log_wage experience, absorb(firm_id year) vce(cluster firm_id)

// Two-way
reghdfe log_wage experience, absorb(worker_id) vce(cluster firm_id year)

// Three-way
reghdfe log_wage experience, absorb(occupation) ///
    vce(cluster worker_id firm_id year)
```

### Other VCE Options

Robust errors allow unequal variances under independence. They do not account for repeated observations from a common cluster.

```stata
reghdfe log_wage experience, absorb(firm_id) vce(robust)
reghdfe log_wage experience, absorb(firm_id) vce(unadjusted)
```

## IV/2SLS with ivreghdfe

Justify the excluded instruments after absorbing the fixed effects. In the two-regressor example the instruments must provide independent variation for both endogenous variables.

```stata
// Basic IV
ivreghdfe log_wage (education = distance_college) experience, ///
    absorb(state_id year) cluster(state_id)

// Multiple endogenous variables
ivreghdfe log_wage (education experience = distance parent_educ sibling_educ) ///
    age married, absorb(state year) cluster(state)

// First stage diagnostics
ivreghdfe log_wage (education = distance) experience, ///
    absorb(state year) cluster(state) first savefirst
est restore _ivreg2_education
est replay

// Endogeneity test
ivreghdfe log_wage (education = distance) experience, ///
    absorb(state year) cluster(state) endog(education)

// LIML and GMM alternatives
ivreghdfe log_wage (education = distance parent_educ) experience, ///
    absorb(state year) cluster(state) liml
ivreghdfe log_wage (education = distance parent_educ) experience, ///
    absorb(state year) cluster(state) gmm2s
```

## Comparison with Other Commands

Stata 19 also supports multiple absorbed effects in `areg`. Compare slopes on a complete sample with no singleton groups before comparing runtime.

```stata
areg wage experience, absorb(firm_id year)
scalar slope = _b[experience]
reghdfe wage experience, absorb(firm_id year)
assert reldif(slope, _b[experience]) < 1e-6
```

## Post-Estimation

The within R-squared measures fit after the fixed effects have been removed. The overall value also reflects those effects. Use the same sample to compare models.

```stata
reghdfe log_wage experience education, absorb(firm_id year) cluster(firm_id) residuals

// Predictions (d and xbd need the residuals option above)
predict double resid, residuals
predict double xb, xb              // excluding FEs
predict double xbd, xbd     // including FEs

assert reldif(log_wage, xbd + resid) < 1e-6 if e(sample)

// Tests
test experience = education
testparm experience education   // joint significance
lincom experience + education

// Stored results
ereturn list
// e(r2_within), e(r2_a), e(rmse), e(N), e(df_a), e(df_r)

// Model comparison
reghdfe log_wage experience, absorb(firm_id year)
est store model1
reghdfe log_wage experience education age, absorb(firm_id year)
est store model2
est table model1 model2, se stats(N r2 r2_a)
```

## Saving Fixed Effects and Residuals

Worker moves can link different firms into a connected group. Check identification and the choice of reference before comparing individual effects, especially across disconnected groups.

```stata
// Save FEs using name=variable syntax in absorb()
reghdfe log_wage experience education, absorb(fe_firm=firm_id fe_year=year)
// Creates fe_firm and fe_year variables

// Save residuals
reghdfe log_wage experience education, absorb(firm_id year) residuals(wage_resid)

// Connected components (for multi-way FEs)
reghdfe log_wage experience, absorb(worker_id firm_id) groupvar(component)
tab component
```

### Analyzing Saved FEs

Observation-level summaries give more weight to firms with more rows. The scatter plot uses one point per firm.

```stata
reghdfe log_wage experience, ///
    absorb(fe_worker=worker_id fe_firm=firm_id fe_year=year) cluster(worker_id)

// Descriptive summaries on estimation rows
tabstat fe_worker fe_firm fe_year if e(sample), stat(mean sd p10 p50 p90) col(stat)

// Collapse to firm level and analyze
preserve
keep if e(sample)
collapse (mean) fe_firm firm_size, by(firm_id)
scatter fe_firm firm_size, msize(tiny)
restore
```

## Integration with Other Packages

### esttab (estout)

Absorbed indicators are absent from the coefficient vector. Record the specification alongside each fit.

```stata
reghdfe log_wage experience, absorb(firm_id) cluster(firm_id)
estadd local years "No"
estimates store m1
reghdfe log_wage experience education, absorb(firm_id year) cluster(firm_id)
estadd local years "Yes"
estimates store m2
esttab m1 m2, se keep(experience education) ///
    stats(N r2_within years, labels("Observations" "Within R-sq" "Year effects"))
```

### coefplot

```stata
reghdfe log_wage experience education age married, ///
    absorb(firm_id year) cluster(firm_id)
coefplot, drop(_cons) xline(0) title("Wage Determinants")
```

### boottest (Wild Bootstrap)

This example assumes firms are nested in states. For compatibility with `boottest` absorb the firm effects alone and enter year indicators explicitly. Check that the assignment and cluster structure justify the test.

```stata
version 19
set seed 20261204
reghdfe outcome treatment controls i.year, absorb(firm_id) cluster(state)
boottest treatment, cluster(state) boottype(wild) reps(999)
```

### ppmlhdfe (Poisson with FEs)

```stata
* Installed once, interactively, into repado (see stata-shared): ppmlhdfe
ppmlhdfe trade_volume tariff, absorb(exporter importer year)
// Handles zeros in dependent variable (no log(0) issue)
```

## Common Pitfalls

If female is constant for each worker, worker effects absorb its level. The interaction with varying experience estimates a difference in slopes. It cannot recover the absorbed level difference.

```stata
reghdfe log_wage c.experience##i.female, absorb(worker_id firm_id year)
test 1.female#c.experience
```
