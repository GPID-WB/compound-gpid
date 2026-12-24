# Binned regression in Stata

## Installation

Install the community package `binsreg` once in the project folder. See [repkit.md](repkit.md) for keeping the same version across runs. Use original data for each example.

```stata
which binsreg
help binsreg
```

## Core syntax and options

`binsreg` groups observations along a predictor and fits a function across those bins. The default chooses a bin count from the data. Choose the polynomial degree and number of smoothness constraints for each layer. A piecewise constant uses `dots(0,0)`. A pointwise interval (`ci`) and a simultaneous band (`cb`) answer different questions.

Use a continuous predictor with many distinct values. Whole years of education can leave too few values for bin selection. A test can stop without an error code. Check that the output reports a test statistic and a p-value. Here education includes fractions of a year.

### Covariate adjustment

List controls after the horizontal variable. Binning residuals from two preliminary regressions generally targets a different relationship. Here the controls enter the fit and the plotted values use their means.

```stata
binsreg wage education experience age, at(mean) dots(0,0) ///
    line(<degree>,<smoothness>) ci(<degree>,<smoothness>) polyreg(2) ///
    title("Wage by education") xtitle("Years of education") ytitle("Hourly wage")
```

## Binary outcomes

The default for `binslogit` and `binsprobit` is the probability scale. Adding `nolink` returns the underlying index, which may fall outside zero to one.

```stata
version 19
set seed 20261204
assert inlist(employed, 0, 1)
binslogit employed age education, ci(<degree>,<smoothness>) ytitle("Employment probability")
binsprobit employed age education, cb(<degree>,<smoothness>) ytitle("Employment probability")
```

## Quantile regression

Estimate conditional quantiles separately. Comparing their graphs alone does not test whether they differ. Choose enough bootstrap draws for stable inference.

```stata
version 19
set seed 20261204    // the bootstrap below draws at random
binsqreg wage education, quantile(0.5) ci(<degree>,<smoothness>)
binsqreg wage education experience, quantile(0.75) ci(<degree>,<smoothness>) vce(bootstrap, reps(100))
```

## Hypothesis testing with binstest

The argument of each shape test is a bound on the function or derivative. It is not a direction code. With `testshaper(c)` the null requires every value to be at least c. With `testshapel(c)` the null requires every value to be at most c. Failure to reject does not prove the restriction.

```stata
version 19
set seed 724
* Nondecreasing mean
binstest wage education, testshaper(0) deriv(1)
* Nonincreasing mean
binstest wage education, testshapel(0) deriv(1)
* Concave mean
binstest wage education, testshapel(0) deriv(2)
* Test a linear conditional median
binstest wage education, estmethod(qreg 0.5) testmodelpoly(1)
```

### Checking the direction

On this simulated curve the second derivative is −8. Reversing the sign makes it +8. The second fit should give stronger evidence against concavity. Inspect the printed null as well as the probability.

```stata
version 19
clear
set seed 958
set obs 1200
generate double x = runiform(-1, 1)
generate double y = 5 - 4*x^2 + rnormal(0, .15)
binstest y x, testshapel(0) deriv(2)
replace y = -y
binstest y x, testshapel(0) deriv(2)
```

### Testing a polynomial

Read the scalar immediately after the fit. A missing value compares above any real threshold, so guard against it before branching. Treat a follow-up test selected from these results as exploratory.

```stata
version 19
set seed 814
binstest wage education experience age, testmodelpoly(1)
local pval_linear = e(pval_poly)
assert inrange(`pval_linear', 0, 1)
if `pval_linear' < <significance_level> {
    binstest wage education experience age, testmodelpoly(2)
}
```

## Pairwise comparison with binspwc

Estimate separate curves and compare groups over their common range. Use the same control variables in both commands.

```stata
version 19
set seed 827
binsreg wage education experience, by(union) dots(0,0) line(<degree>,<smoothness>)
binspwc wage education experience, by(union) vce(robust)
```

## Bin selection with binsregselect

Compare quantile-spaced bins with equal-width bins. Keep the controls and polynomial specification fixed when comparing spacing rules.

```stata
binsregselect wage education experience, binspos(qs)
binsregselect wage education experience, binspos(es)
```

## Practical examples

### Plot a derivative

The first derivative measures a local slope in outcome units per unit of the predictor. Use degree at least one. This slope alone has no causal interpretation.

```stata
version 19
set seed 471
binsreg wage education, deriv(1) line(<degree>,<smoothness>) cb(<degree>,<smoothness>) ///
    title("Slope of the wage profile")
```

### Save data for a custom plot

Request intervals before reading their columns. Dots and intervals may use different grids. Each layer has its own horizontal coordinate. Preserve the analysis data while using the saved plot data.

```stata
preserve
binsreg wage education, ci(<degree>,<smoothness>) savedata(bindata) replace
use bindata, clear
confirm variable dots_fit dots_x CI_l CI_r CI_x
twoway (rcap CI_l CI_r CI_x) (scatter dots_fit dots_x)
restore
```

### Compare quantiles

```stata
binsqreg wage education experience, quantile(0.25) name(q25, replace)
binsqreg wage education experience, quantile(0.75) name(q75, replace)
graph combine q25 q75, title("Wage distribution by education")
```
