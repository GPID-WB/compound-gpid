# Instrumental Variables Packages: ivreg2 and ivreghdfe

## Overview

Use `ivreg2` to inspect identification tests, `ivreghdfe` to absorb fixed
effects and `help xtivreg2` for panel estimators.

## Installation

Follow `stata-shared` to pin `ivreg2` and `ranktest`. The absorbed models
also need `ivreghdfe`, `reghdfe` and `ftools`. The effective F example uses
`weakivtest` and `avar`.

## Basic Syntax

The variables after the equals sign are excluded instruments. These
templates illustrate syntax. The names alone imply no credible exclusion.
Explain why each instrument predicts the endogenous variable and is
unrelated to the structural error after conditioning on controls.

```stata
// Basic IV
ivreg2 mpg foreign (price = weight length turn), first robust

// Multiple endogenous variables
ivreg2 mpg foreign (price price2 = weight length turn headroom), first robust

// ivreghdfe with fixed effects
ivreghdfe mpg (price = weight length), absorb(firm year) cluster(firm)
```

## First-Stage Diagnostics

Partial R-squared measures how much of the variation left after controls
the excluded instruments explain. Read its row in `e(first)` for the
regressor of interest. The clustered weak identification statistic here
is the Kleibergen–Paap F. Do not apply homoskedastic Stock–Yogo critical
values to it.

```stata
ivreg2 mpg foreign (price = weight length), cluster(firm) first
matrix stage = e(first)
scalar partial_r2 = stage[rownumb(stage,"pr2"), colnumb(stage,"price")]
scalar kp_f = e(widstat)
assert !missing(partial_r2, kp_f)
display partial_r2
```

## Weak Instruments Testing

### Anderson-Rubin Test

Request first-stage statistics to obtain the Anderson–Rubin p-value.
Here the joint null includes a zero coefficient on price and the validity
of the overidentifying restrictions. Rejection need not isolate price.

```stata
ivreg2 mpg foreign (price = weight length turn), robust ffirst
scalar ar_p = e(archi2p)
assert !missing(ar_p)
display ar_p
```

### Effective F

For one endogenous regressor compare the effective F with the critical
value for the estimator and tolerated bias. Choose `<tau>` from 5, 10,
20 or 30, expressed as a percent of the benchmark bias used by
`weakivtest`. This diagnostic alone cannot validate ordinary confidence intervals.

```stata
local tau <tau>
ivreg2 wage experience (education = parent_edu sibling_edu), first robust
weakivtest
scalar f_eff = r(F_eff)
scalar f_crit = r(c_TSLS_`tau')
assert !missing(f_eff, f_crit)
display "Effective F = " f_eff " and 2SLS critical value = " f_crit
```

## Overidentification Tests

An overidentified model has more independent instruments than regressors.
Failure to reject the joint moment restrictions cannot establish validity.

```stata
ivreg2 mpg foreign (price = weight length turn), robust

scalar j_stat = e(j)
scalar j_p = e(jp)     // p > <significance_level>: cannot reject instrument validity
```

### C-Statistic (Difference-in-Hansen)

Assess the additional restriction for turn, assuming the remaining instruments are valid and identify the model. Adding turn as a regressor instead changes the equation.

```stata
ivreg2 mpg foreign (price = weight length turn), robust orthog(turn)
display "C statistic = " e(cstat) " and p = " e(cstatp)
```

## Endogeneity Tests

With credible instruments, test whether education can be treated as
exogenous. Weak instruments can leave this test with low power.

```stata
ivreg2 wage experience (education = parent_edu sibling_edu), robust endog(education)
scalar endog_p = e(estatp)
assert !missing(endog_p)
display endog_p
```

## Standard Errors

The first fit allows unequal variances across independent observations. The second allows dependence within firms. The third also adds fixed effects and allows dependence within years.

```stata
ivreg2 y x1 (x2 = z1 z2), robust
ivreg2 y x1 (x2 = z1 z2), cluster(firm)
ivreghdfe y x1 (x2 = z1 z2), absorb(firm year) cluster(firm year)
```

### HAC Standard Errors

For one equally spaced series, include `robust` to allow both unequal error variances and serial correlation. Bartlett bandwidth four uses three nonzero lags. Choose the bandwidth for the study.

```stata
tsset time
ivreg2 y x1 (x2 = z1), robust bw(4) kernel(bartlett)
```

## LIML, GMM, and Alternative Estimators

The numeric choices for Fuller and k-class are examples. Changing the estimator does not establish identification.

```stata
ivreg2 y x1 (x2 = z1 z2), robust first           // 2SLS (default)
ivreg2 y x1 (x2 = z1 z2), liml robust first       // LIML
ivreg2 y x1 (x2 = z1 z2), fuller(1) robust first  // Fuller's modified LIML
ivreg2 y x1 (x2 = z1 z2), gmm2s robust first      // Two-step efficient GMM
ivreg2 y x1 (x2 = z1 z2), cue robust first        // Continuously Updated Estimator
ivreg2 y x1 (x2 = z1 z2), kclass(1.1) robust      // General k-class
```

## Partial Out Options and ivreghdfe

List the controls in the model before removing them with `partial()`. Compare the slope with an explicit control.

```stata
ivreg2 wage experience age (education = parent_edu), robust
scalar full_slope = _b[education]
ivreg2 wage experience age (education = parent_edu), partial(age) robust
assert reldif(full_slope, _b[education]) < 1e-6
```

### ivreghdfe Usage

Separate firm and year effects leave within-firm changes net of common year shifts. Interacting firm with year would absorb every observation in a panel with one row per firm and year.

```stata
ivreghdfe wage experience (education = parent_edu sibling_edu), ///
    absorb(firm_id year) cluster(firm_id) first
display e(widstat)
display e(jp)
```

### Enhanced Diagnostics with savefirst

Store the structural fit before restoring a first stage or reduced form if it will be needed again.

```stata
ivreghdfe wage experience (education = parent_edu sibling_edu), ///
    absorb(firm_id year) cluster(firm_id) first savefirst saverf

estimates restore _ivreg2_education    // First-stage for education
estimates restore _ivreg2_wage         // Reduced-form
```

## Quick Diagnostic Program

For an overidentified robust fit with one endogenous regressor, check that all three tests returned numbers.

```stata
capture program drop iv_diagnostics
if _rc & _rc != 111 exit _rc
program define iv_diagnostics
    version 19
    if missing(e(jp), e(estatp), e(archi2p)) {
        display as error "Need an overidentified fit with endog() and first."
        exit 498
    }
    display "Hansen J p = " e(jp)
    display "Endogeneity p = " e(estatp)
    display "Anderson-Rubin p = " e(archi2p)
end

ivreg2 ln_wage age tenure (grade = parent_edu sibling_edu), robust first endog(grade)
iv_diagnostics
```
