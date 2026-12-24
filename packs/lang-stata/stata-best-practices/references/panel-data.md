# Panel Data Analysis in Stata

## Setting Up Panel Data: xtset

Use a numeric identifier for each unit. Every unit and date pair must
be unique. Check the spacing before forming lags. Each section below
uses its own panel identifiers.

```stata
isid country year
xtset country year, yearly
xtdescribe
```

## Lags, Leads and Differences in Panel Data

A gap makes a lag missing even when the preceding row exists. A second difference is a change in the first difference.

```stata
generate double previous = L.gdp
generate double next_period = F.gdp
generate double change = D.gdp
generate double acceleration = D2.gdp
xtreg consumption L.gdp L.income, fe
```

## Descriptive Commands

`xtsum` compares overall dispersion, dispersion of group means, and dispersion within groups. With unequal group sizes the summaries weight groups differently.

```stata
xtset idcode year
xtsum ln_wage age tenure
```

For a binary variable, a unit may appear in both between-group categories if its status changes.

```stata
xttab union
```

```stata
xttrans union    // Transition matrix between states over time
```

## Fixed Effects (FE)

Unit effects remove additive differences that stay constant over time.
A time-invariant predictor has no remaining variation. Year indicators
remove common year shocks. If age equals year minus birth year exactly,
unit and year effects absorb its linear trend.

```stata
xtreg ln_wage age tenure, fe
xtreg ln_wage age tenure, fe vce(robust)
xtreg ln_wage age tenure, fe vce(cluster idcode)

// Entity AND time fixed effects
xtreg ln_wage age tenure i.year, fe
testparm i.year                         // Joint test of year indicators
```

### reghdfe - High-Dimensional Fixed Effects

```stata
* Installed once, interactively, into repado (see stata-shared): reghdfe
reghdfe ln_wage age tenure, absorb(idcode)
reghdfe ln_wage age tenure, absorb(idcode year)
reghdfe ln_wage age tenure, absorb(idcode year) vce(cluster idcode year)  // Two-way clustering
```

## Random Effects (RE)

Random effects uses variation within and between units. It requires the
unit effect to be uncorrelated with the regressors, conditional on the
specified controls. The `theta` option reports the fraction of the unit
mean subtracted in the transformation.

```stata
xtreg ln_wage age tenure, re theta
xtreg ln_wage age tenure, re vce(robust)
xtreg ln_wage age tenure female, re      // Can include time-invariant vars
```

```stata
xtreg ln_wage age tenure, be     // Uses group means only
reg ln_wage age tenure           // Pooled OLS (ignores panel structure)
```

## First Differences (FD)

Differencing consecutive values removes the unit effect. Omitting the constant below assumes no common drift.

```stata
xtset country year
regress D.gdp D.investment D.population, noconstant vce(cluster country)
```

## Hausman Test: FE vs RE

The conventional comparison assumes both estimators are consistent and
random effects is efficient under the null. Fit the same sample and use
conventional standard errors for this test. Nonrejection does not establish
the random effects assumptions.

```stata
quietly xtreg ln_wage age tenure, fe
generate byte used = e(sample)
estimates store fixed

quietly xtreg ln_wage age tenure if used, re
estimates store random

hausman fixed random
```

### Mundlak Test (Alternative)

For a clustered comparison, add unit means of the time-varying predictors and test their coefficients jointly. This checks a particular form of dependence between the unit effect and those predictors.

```stata
generate byte complete = !missing(ln_wage, age, tenure)
bysort idcode: egen double mean_age = mean(age) if complete
bysort idcode: egen double mean_tenure = mean(tenure) if complete
xtreg ln_wage age tenure mean_age mean_tenure if complete, re vce(cluster idcode)
test mean_age mean_tenure
```

## Testing for Panel Effects

The null is zero unit-effect variance. This test does not choose between fixed and random effects.

```stata
xtreg ln_wage age tenure, re
xttest0
```

## Dynamic Panel Data Models

A lagged outcome can correlate with the transformed error in a short
fixed effects panel. The next fits assume w and k are strictly exogenous
and the level errors have no serial correlation. `xtabond` and `xtdpdsys`
add the first outcome lag automatically. Use `lags(2)` to include two.
Supplying the lag again as a regressor can put it in the instrument list.
For common shocks see [year effects in xtabond2](../packages/xtabond2.md#difference-gmm-arellano-bond).

### xtabond - Arellano-Bond (Difference GMM)

```stata
xtset id year
xtabond n w k, vce(robust)
estat abond
xtabond n w k, lags(2) maxldep(3) vce(robust)
```

### xtdpdsys - Blundell-Bond (System GMM)

The added level equation needs further assumptions, including that lagged changes used as instruments are uncorrelated with unit effects.

```stata
xtdpdsys n L(0/1).(w k), vce(robust)
xtdpdsys n w k, lags(2) maxldep(2) vce(robust)
```

### Dynamic Panel Diagnostics

Second-order correlation in differenced errors casts doubt on the usual lag instruments. Use `estat abond` after the robust difference fit above. The Sargan test below needs conventional variance assumptions. It is unavailable after the robust fit.

```stata
xtabond n w k
estat sargan
```

### xtabond2 (User-Written, More Flexible)

Here the lag is explicit. Compare the difference estimates on a complete balanced panel. See [xtabond2](../packages/xtabond2.md) for instrument choices.

```stata
xtabond n w k, vce(robust)
scalar lag_slope = _b[L.n]
xtabond2 n L.n w k, gmm(n, lag(2 .)) iv(w k) noleveleq robust
assert reldif(_b[L.n], lag_slope) < 1e-6
```

## Summary Table

| Fit | Example after `xtset id year` |
|---|---|
| Difference GMM | `xtabond y x, vce(robust)` |
| System GMM | `xtdpdsys y x, vce(robust)` |
| Fixed effects | `xtreg y x, fe` |
| Random effects | `xtreg y x, re` |
