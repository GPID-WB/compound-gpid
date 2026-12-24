# nprobust in Stata

Use `kdrobust` for a density and `lprobust` for a conditional mean or its derivative. Each uses a weighting function (`kernel()`) to give observations near the evaluation point more influence. The bandwidth controls the size of the neighborhood. A bias correction changes both the estimate and its uncertainty. Pair each corrected estimate with its corresponding standard error.

## Installation

Install the community package from the [nprobust Stata distribution](https://raw.githubusercontent.com/nppackages/nprobust/master/stata/nprobust.pkg) once in the project folder as described in [repkit.md](repkit.md). Check the installed commands and record their versions. The examples use fresh copies of the input data.

```stata
which kdrobust
which kdbwselect
which lprobust
which lpbwselect
```

## Density estimation with kdrobust

For a numerical check, draw a uniform variable between −1 and 1. Its density at zero is one half. A single sample will differ. Inspect the bandwidths actually used and compare the corrected estimate with the known value.

```stata
version 19
clear
set seed 493
set obs 1000
generate double x = runiform(-1,1)
generate double point = 0 in 1
kdrobust x, eval(point) h(.4) genvars
matrix list e(Result)
assert abs(kdrobust_eval[1]) < 1e-10
display kdrobust_tau_bc[1]
display kdrobust_se_rb[1]
```

In the tested version, `kdrobust` with `h(.4) b(.6)` used .4 for both widths. Its default ratio is one. Check the reported widths before relying on a requested value. Sparse neighborhoods can also widen a bandwidth.

### Density plot

Use the evaluation coordinates for both layers. The intervals describe uncertainty at individual points. They do not cover the whole curve jointly at the stated level.

```stata
kdrobust price, genvars
twoway (rarea kdrobust_CI_l_rb kdrobust_CI_r_rb kdrobust_eval, sort fcolor(navy%15)) ///
       (line kdrobust_tau_bc kdrobust_eval, sort lcolor(navy)), ///
       legend(order(2 "Density" 1 "Pointwise interval"))
```

## Bandwidth selection with kdbwselect

`kdbwselect` stores the points separately from its two bandwidth columns. A width from the first row belongs to that point. Avoid applying it to a whole grid by accident.

```stata
kdbwselect price, bwselect(mse-dpi)
matrix points = e(eval)
matrix widths = e(bws)
assert rowsof(points) == rowsof(widths)
matrix selected = points, widths
matrix list selected
```

## Local polynomial regression with lprobust

The default local linear fit estimates the level. Set `deriv(1)` for the slope. Keep track of the unit of the predictor when interpreting a derivative.

```stata
generate double tonnes = weight / 1000    // Input weight in kilograms
lprobust mpg tonnes
lprobust mpg tonnes, deriv(1)
```

For repeated observations on each person, the following fit allows errors to be correlated within an identifier. Check the variance method and the number of independent clusters.

```stata
assert !missing(ln_wage, tenure, idcode)
lprobust ln_wage tenure, vce(cluster idcode)
display e(vce_type)
```

### Plotting estimates

```stata
lprobust mpg weight, genvars

twoway (scatter mpg weight, mcolor(gs12) msize(vsmall)) ///
       (line lprobust_tau_bc lprobust_eval, lcolor(navy) lwidth(medium)) ///
       (rarea lprobust_CI_l_rb lprobust_CI_r_rb lprobust_eval, ///
        fcolor(navy%15) lwidth(none)), ///
       legend(order(1 "Data" 2 "Fit" 3 "Confidence interval"))
```

### Comparing subgroup fits

Separate automatic grids can put different predictor values on the same row. For a visual comparison, keep each fit's own coordinates. For a difference, choose a shared grid where both groups have support.

```stata

lprobust mpg weight if foreign==0, genvars
rename lprobust_tau_bc fit_domestic
rename lprobust_eval eval_domestic
drop lprobust_*

lprobust mpg weight if foreign==1, genvars
rename lprobust_tau_bc fit_foreign
rename lprobust_eval eval_foreign

twoway (line fit_domestic eval_domestic, lcolor(navy)) ///
       (line fit_foreign eval_foreign, lcolor(maroon)), ///
       legend(order(1 "Domestic" 2 "Foreign"))
```

## Bandwidth selection with lpbwselect

Unlike the density selector, this command puts the point in the first column. Here the chosen point is 3,000 in the units of weight. Verify it lies inside the sample range. Use the same point and polynomial order when applying the two widths.

```stata
summarize weight, meanonly
assert r(min) < 3000 & 3000 < r(max)
generate double point = 3000 in 1
lpbwselect mpg weight, eval(point) bwselect(ce-dpi)
matrix widths = e(bws)
assert widths[1,1] == 3000
local h_opt = widths[1,2]
local b_opt = widths[1,3]
lprobust mpg weight, eval(point) h(`h_opt') b(`b_opt')
matrix list e(Result)
```

## Bandwidth selection methods

On a grid the two selectors default to `mse-dpi`, targeting squared error point by point. The estimators default to `imse-dpi` there, targeting error across the grid. `ce-dpi` targets interval coverage. Check `e(bwselect)` and the returned widths. Do not assume one rule always gives a wider neighborhood.

```stata
// Compare methods
lpbwselect mpg weight, bwselect(all)
// Compare the bandwidths at each evaluation point.
```

## Common use cases

### Compare a local fit with a quadratic

```stata

// Non-parametric age-wage profile
keep if !missing(ln_wage, age)
lprobust ln_wage age, genvars

// Compare to quadratic
gen double age2 = age^2
reg ln_wage age age2
predict double wage_quad

twoway (line lprobust_tau_bc lprobust_eval, lcolor(navy)) ///
       (line wage_quad age, sort lcolor(maroon) lpattern(dash)), ///
       legend(order(1 "Non-parametric" 2 "Quadratic"))
```

### Plot a discontinuity

Keep separate fits on the two sides. The gap between two plotted endpoints alone does not estimate the jump at the cutoff. See [rdrobust.md](rdrobust.md) for estimation at the threshold.

```stata
// Non-parametric fit on each side of cutoff
lprobust y x if x < 0, genvars
rename lprobust_tau_bc fit_left
rename lprobust_eval eval_left
drop lprobust_*

lprobust y x if x >= 0 & x < ., genvars
rename lprobust_tau_bc fit_right
rename lprobust_eval eval_right

twoway (scatter y x, msize(tiny) mcolor(gs12)) ///
       (line fit_left eval_left, lcolor(navy)) ///
       (line fit_right eval_right, lcolor(navy)), ///
       xline(0, lpattern(dash)) legend(off)
```

### Compare means at common predictor values

Here `x` ranges from −1 to 1 in both groups. Select an interior grid and verify the returned coordinates before subtracting. This gives conditional differences. A treatment-effect interpretation requires separate identification assumptions.

```stata
assert inlist(treatment, 0, 1) & !missing(x,y)
range x_grid -.7 .7 30
foreach g in 0 1 {
    lprobust y x if treatment == `g', eval(x_grid) genvars
    assert abs(lprobust_eval - x_grid) < 1e-7 in 1/30
    assert !missing(lprobust_tau_bc) in 1/30
    rename lprobust_tau_bc fit`g'
    drop lprobust_*
}
generate double difference = fit1 - fit0
line difference x_grid, sort
```

### Residual association

A smooth of two residuals describes their association. Removing separate linear predictions does not generally recover a nonlinear conditional mean.

```stata

// Partial out covariates from both Y and X
keep if !missing(mpg, weight, foreign, rep78)
reg mpg foreign rep78
predict mpg_resid, residuals
reg weight foreign rep78
predict weight_resid, residuals

// Non-parametric regression on residuals
lprobust mpg_resid weight_resid, plot
```

## Stored results

Use `ereturn list` immediately after a fit. All four commands store `e(N)`, `e(kernel)` and `e(bwselect)`. Both estimators store `e(level)` and `e(Result)`. With `genvars` the corrected estimate ends in `_tau_bc`, its standard error in `_se_rb`, and its interval bounds in `_CI_l_rb` and `_CI_r_rb`. These rows describe the evaluation grid.
