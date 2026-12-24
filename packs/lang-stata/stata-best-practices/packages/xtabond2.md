# xtabond2: Dynamic Panel GMM Estimation

## Overview

Use this estimator for short panels with many independent units when
lagged outcomes or other predictors correlate with the model error.
Identify which past values are credible instruments before fitting.
See `stata-shared` for project package setup and `help xtabond2` for the
installed version.

## The Dynamic Panel Problem

With a lagged outcome and unit effects, subtracting each unit's mean
creates a correlation between the transformed lag and error. Pooled and
fixed effects estimates are useful comparisons. Neither is a guaranteed
bound on a particular sample estimate.

The examples use a panel declared with `xtset id year`. The first pair
assumes w and k are strictly exogenous, and the level error has no serial
correlation. The worked example below generates such a panel.

## Difference GMM (Arellano-Bond)

`noleveleq` removes the level equation. Specifying `equation(diff)` inside
`iv()` restricts only those instruments. Here the transformed equation
uses levels of n from two periods back and earlier.

```stata
xtabond2 n L.n w k, gmm(n, lag(2 .)) iv(w k) noleveleq robust

// Use year effects in the model and instruments when common shocks move units together.
xtabond2 n L.n w k i.year, gmm(n, lag(2 3) collapse) iv(w k i.year) noleveleq robust twostep small
```

If Stata reports a singular covariance matrix, check for redundant instruments by repeating the fit with hand-made 0/1 indicators, one for each date left after differencing and lagging.

## System GMM (Blundell-Bond)

By default the model also includes a level equation. Lagged differences
can instrument the lagged outcome there if they are orthogonal to the
unit effect and the current error. With the following `iv()` choice,
w and k must also be uncorrelated with the unit effect. Persistence
alone does not establish these additional restrictions.

```stata
xtabond2 n L.n w k, gmm(n, lag(2 .) collapse) iv(w k) robust twostep
```

## Basic Syntax and Usage

### Variable Treatment

Here y denotes the outcome. For the next three examples use only
the differenced equation. Choose one specification based on timing.

Strictly exogenous predictors can enter as their own differenced instruments.

```stata
xtabond2 y L.y x1 x2, ///
    gmm(y, lag(2 3) collapse) iv(x1 x2) noleveleq robust
```

A predetermined x can respond to past shocks but is orthogonal to current and future shocks. Its first lag can be used.

```stata
xtabond2 y L.y x, ///
    gmm(y, lag(2 3) collapse) gmm(x, lag(1 3) collapse) noleveleq robust
```

If x can also respond to current shocks, start with its second lag, assuming earlier values are valid.

```stata
xtabond2 y L.y x, ///
    gmm(y x, lag(2 3) collapse) noleveleq robust
```

### Multiple Variables with Different Treatments

Here x1 is strictly exogenous, x2 predetermined and x3 endogenous.

```stata
xtabond2 y L.y x1 x2 x3, ///
    gmm(y x3, lag(2 4) collapse) gmm(x2, lag(1 3) collapse) ///
    iv(x1) noleveleq robust twostep
```

## Instrument Creation

Lag limits refer to the variable inside `gmm()`. For the differenced
equation, `gmm(y, lag(2 3))` and `gmm(L.y, lag(1 2))` both use y at
dates t−2 and t−3. Using `lag(2 3)` on L.y would start at t−3.

## Lag Limits and the Collapse Option

Without `collapse`, separate columns can be created for different dates
and lags. Collapsing combines dates within a lag. Compare the instrument
count at a fixed lag range and report it alongside the group count.
Too many instruments can overfit and weaken specification tests. No
particular ratio guarantees valid inference.

```stata
xtabond2 n L.n w k, gmm(n, lag(2 .)) iv(w k) noleveleq robust
scalar uncollapsed = e(j)
xtabond2 n L.n w k, gmm(n, lag(2 .) collapse) iv(w k) noleveleq robust
display "Instruments before and after collapse = " uncollapsed " and " e(j)
```

```stata
display "Instruments = " e(j)
display "Groups = " e(N_g)
```

## Orthogonal Deviations

Forward orthogonal deviations use future observations within each unit to remove its fixed effect. This can preserve observations when dates are missing. This example uses system GMM and requires the additional level restrictions.

```stata
xtabond2 y L.y x, ///
    gmm(y, lag(2 3) collapse) ///
    iv(x) ///
    robust twostep orthogonal small
```

## One-Step vs Two-Step Estimation

One step is the default. Two steps use first-step residuals to update
the weighting matrix. With `twostep`, `robust` requests the Windmeijer
correction to the variance estimate. `small` requests t and F statistics.

## Standard Errors

The default cluster identifier for robust inference is the panel unit.
Justify independence across units. Here the system fit uses a short,
collapsed lag range.

```stata
xtabond2 y L.y x, ///
    gmm(y, lag(2 3) collapse) ///
    iv(x) ///
    robust twostep small
```

## Diagnostic Tests

- With uncorrelated level errors, adjacent differences share one shock.
  First-order correlation in differences is therefore expected.
- Second-order correlation in differences casts doubt on the usual lag
  instruments. Investigate the error process before changing the lags.
- The Hansen test checks the joint overidentifying restrictions. A large
  p-value cannot prove instrument validity. Sargan requires stronger
  variance assumptions.
- For a subset, inspect the difference-in-Hansen results when reported.
  Replacing one instrument set with an unrelated one and subtracting
  statistics does not test a nested restriction.

```stata
xtabond2 n L.n w k, gmm(n, lag(2 3) collapse) iv(w k) robust twostep small
display "AR(1) and AR(2) p-values = " e(ar1p) " and " e(ar2p)
display "Hansen p-value = " e(hansenp)
display "Instruments and groups = " e(j) " and " e(N_g)
```

## Complete Dynamic Panel Workflow

### Steps 1-3: Data Prep and Baselines

The simulated lag coefficient is 0.6. Starting n around its unit mean
makes the extra level restrictions plausible by construction. Run these
blocks in sequence.

```stata
version 19
clear
set seed 98221
set obs 3200
generate int id = ceil(_n/8)
generate int year = 1 + mod(_n-1,8)
xtset id year
by id: generate double unit = rnormal() if _n == 1
by id: replace unit = unit[1]
generate double w = rnormal()
generate double k = rnormal()
generate double n = unit/0.4 + 1.75*rnormal()
by id: replace n = 0.6*n[_n-1] + 0.7*w - 0.35*k + unit + rnormal() if _n > 1
regress n L.n w k, vce(cluster id)
estimates store ols
xtreg n L.n w k, fe vce(cluster id)
estimates store fe
```

### Steps 4-5: GMM Estimation

```stata
xtabond2 n L.n w k, gmm(n, lag(2 3) collapse) iv(w k) noleveleq robust twostep small
estimates store diff_gmm
xtabond2 n L.n w k, gmm(n, lag(2 3) collapse) iv(w k) robust twostep small
estimates store sys_gmm
estimates table ols fe diff_gmm sys_gmm, b se stats(N N_g)
estimates table diff_gmm sys_gmm, stats(j ar1p ar2p hansenp)
```

### Step 6: Robustness

```stata
forvalues maxlag = 2/4 {
    quietly xtabond2 n L.n w k, gmm(n, lag(2 `maxlag') collapse) ///
        iv(w k) robust twostep small
    display "Max lag = " `maxlag' " slope = " _b[L.n] ///
        " AR(2) p = " e(ar2p) " Hansen p = " e(hansenp) " count = " e(j)
}
```

### Step 7: Postestimation

For a stable model with a single lag, divide a contemporaneous slope by one minus the lag coefficient for the long-run response to a permanent change.

```stata
estimates restore sys_gmm
nlcom (lr_w: _b[w] / (1 - _b[L.n])) ///
      (lr_k: _b[k] / (1 - _b[L.n]))
```

## Troubleshooting

If results are sensitive to lag depth or collapse, report that sensitivity.
Check gaps, the dates of available instruments and the economic argument for
each moment. Compare with `xtabond` using matching instruments as in
[panel data](../references/panel-data.md).
