# nprobust: Nonparametric Kernel-Based Estimation and Robust Bias-Corrected Inference

## Overview

**nprobust** provides density estimation with a weighting function (the `kernel()` option) and local polynomial regression with robust bias-corrected confidence intervals and automatic bandwidth selection.

"Robust bias-corrected" means the package addresses coverage distortions that arise when standard bias-correction is used -- conventional bias-corrected CIs can have incorrect coverage; nprobust fixes this.

### Main Commands

1. **kdrobust** - Density estimation (weighted by `kernel()`) with robust inference
2. **kdbwselect** - Bandwidth selection for that density estimation
3. **lprobust** - Local polynomial regression with robust inference
4. **lpbwselect** - Bandwidth selection for local polynomial regression

## Installation

Install it once, interactively, into the project's ado folder (see `repkit.md`, `repado`):
`net install nprobust, from(https://raw.githubusercontent.com/nppackages/nprobust/master/stata) replace`.
An analysis do-file does not install it.

---

## kdrobust: Density Estimation with a Weighting Function

### Syntax

```stata
kdrobust varname [if] [in] [, options]
```

### Key Options

| Option | Description | Default |
|--------|-------------|---------|
| `eval(varname)` | Custom evaluation points | 30 quantile-spaced |
| `neval(#)` | Number of evaluation points | 30 |
| `h(varname\|#)` | Main bandwidth | Data-driven |
| `b(varname\|#)` | Bias correction bandwidth | Data-driven |
| `kernel(type)` | `epanechnikov`, `uniform` | epanechnikov |
| `bwselect(method)` | Bandwidth selection method | mse-dpi (single), imse-dpi (multiple) |
| `level(#)` | Confidence level | 95 |
| `genvars` | Generate result variables (prefix: `kdrobust_`) | -- |
| `plot` | Produce density plot with CIs | -- |
| `graph_options(string)` | Pass options to twoway graph | -- |

### Generated Variables (with genvars)

- `kdrobust_eval` - Evaluation points
- `kdrobust_h`, `kdrobust_b` - Main and bias bandwidths
- `kdrobust_tau_us` - Conventional density estimate
- `kdrobust_tau_bc` - Bias-corrected density estimate
- `kdrobust_se_us`, `kdrobust_se_rb` - Conventional and robust SEs
- `kdrobust_CI_l_rb`, `kdrobust_CI_r_rb` - Robust CI bounds

### Examples

```stata
sysuse auto, clear

// Basic estimation
kdrobust price

// With plot
kdrobust price, plot graph_options(title("Price Distribution") ///
    xtitle("Price") ytitle("Density"))

// Custom evaluation grid with saved results
summarize price
range price_grid `r(min)' `r(max)' 50
kdrobust price, eval(price_grid) genvars

// Custom visualization from saved results
twoway (line kdrobust_tau_bc kdrobust_eval, lcolor(navy)) ///
       (rarea kdrobust_CI_l_rb kdrobust_CI_r_rb kdrobust_eval, ///
        fcolor(navy%20) lcolor(none)), ///
       legend(order(1 "Density" 2 "Confidence interval"))

// Compare weighting functions
drop kdrobust_*
kdrobust price, kernel(epanechnikov) genvars
rename kdrobust_tau_bc f_epa
drop kdrobust_*
kdrobust price, kernel(uniform) genvars
rename kdrobust_tau_bc f_uniform

// Compare all bandwidth methods
kdbwselect price, bwselect(all)
```

---

## kdbwselect: Bandwidth Selection for Density

### Syntax

```stata
kdbwselect varname [if] [in] [, eval() neval() kernel() bwselect()]
```

### Example

```stata
sysuse auto, clear

kdbwselect price
matrix list e(bws)   // h and b for each evaluation point

// Compare all methods
kdbwselect price, bwselect(all)

// Use selected bandwidth in kdrobust
kdbwselect price, bwselect(mse-dpi)
matrix bw_result = e(bws)
local h_opt = bw_result[1,1]
kdrobust price, h(`h_opt')
```

---

## lprobust: Local Polynomial Regression

### Syntax

```stata
lprobust depvar indepvar [if] [in] [, options]
```

### Key Options

| Option | Description | Default |
|--------|-------------|---------|
| `p(#)` | Polynomial order | 1 (local linear) |
| `q(#)` | Bias correction polynomial order | p+1 |
| `deriv(#)` | Derivative order to estimate | 0 (the function) |
| `eval(varname)` | Custom evaluation points | 30 quantile-spaced |
| `neval(#)` | Number of evaluation points | 30 |
| `h(varname\|#)` | Main bandwidth | Data-driven |
| `b(varname\|#)` | Bias correction bandwidth | Data-driven |
| `kernel(type)` | `epanechnikov`, `triangular`, `uniform` | epanechnikov |
| `bwselect(method)` | Bandwidth selection method | mse-dpi / imse-dpi |
| `vce(type)` | Variance estimator | nn |
| `level(#)` | Confidence level | 95 |
| `interior` | Treat all points as interior for bandwidth selection | -- |
| `genvars` | Generate result variables (prefix: `lprobust_`) | -- |
| `plot` | Create visualization | -- |

### VCE Options

| VCE Type | Description |
|----------|-------------|
| `nn` | Nearest neighbor heteroskedasticity-robust (default) |
| `hc0`-`hc3` | HC variance estimators (`hc3` most conservative) |
| `cluster clustvar` | Cluster-robust |
| `nncluster clustvar` | Nearest neighbor cluster-robust |

### Generated Variables (with genvars)

- `lprobust_eval` - Evaluation points
- `lprobust_h`, `lprobust_b` - Bandwidths
- `lprobust_N` - Effective sample size
- `lprobust_tau_us`, `lprobust_tau_bc` - Conventional and bias-corrected estimates
- `lprobust_se_us`, `lprobust_se_rb` - Conventional and robust SEs
- `lprobust_CI_l_rb`, `lprobust_CI_r_rb` - Robust CI bounds

### Examples

```stata
sysuse auto, clear
replace weight = weight/1000   // Thousands of pounds for polynomial fits

// Basic local linear regression
lprobust mpg weight
lprobust mpg weight, plot

// Custom evaluation grid
summarize weight
range weight_grid `r(min)' `r(max)' 50
lprobust mpg weight, eval(weight_grid) plot ///
    graph_options(title("MPG vs Weight") xtitle("Weight") ytitle("MPG"))

// Higher-order polynomials
lprobust mpg weight, p(1) genvars    // local linear
rename lprobust_tau_bc fit_p1
drop lprobust_*
lprobust mpg weight, p(2) genvars    // local quadratic
rename lprobust_tau_bc fit_p2

// Estimating derivatives
lprobust mpg weight, deriv(0)   // function
lprobust mpg weight, deriv(1)   // first derivative (slope)

// Cluster-robust inference
webuse nlswork, clear
keep if !missing(ln_wage, tenure)
lprobust ln_wage tenure, vce(cluster idcode)
sysuse auto, clear

// Coverage error optimal bandwidth (better for inference)
lprobust mpg weight, bwselect(ce-dpi)
```

### Custom Visualization

```stata
sysuse auto, clear
lprobust mpg weight, genvars

twoway (scatter mpg weight, mcolor(gs12) msize(vsmall)) ///
       (line lprobust_tau_bc lprobust_eval, lcolor(navy) lwidth(medium)) ///
       (rarea lprobust_CI_l_rb lprobust_CI_r_rb lprobust_eval, ///
        fcolor(navy%15) lwidth(none)), ///
       legend(order(1 "Data" 2 "Fit" 3 "Confidence interval"))
```

### Comparing Subgroup Fits

```stata
sysuse auto, clear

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

---

## lpbwselect: Bandwidth Selection for Local Polynomial

### Syntax

```stata
lpbwselect depvar indepvar [if] [in] [, p() deriv() eval() neval() kernel() bwselect() vce()]
```

### Example

```stata
sysuse auto, clear

lpbwselect mpg weight
matrix list e(bws)

// All methods
lpbwselect mpg weight, bwselect(all)

// Derivative estimation needs different bandwidth
lpbwselect mpg weight, deriv(0)
lpbwselect mpg weight, deriv(1)   // typically larger bandwidth

// Use in lprobust
generate point = 3000 in 1
lpbwselect mpg weight, eval(point) bwselect(ce-dpi)
matrix bw_result = e(bws)
local h_opt = bw_result[1,2]
local b_opt = bw_result[1,3]
lprobust mpg weight, eval(point) h(`h_opt') b(`b_opt')
```

---

## Bandwidth Selection Methods

| Method | Full Name | Use Case |
|--------|-----------|----------|
| `mse-dpi` | MSE-optimal, direct plug-in | Minimizes mean squared error at each point |
| `imse-dpi` | Integrated MSE-optimal, DPI | Minimizes integrated mean squared error over the grid |
| `mse-rot` | MSE-optimal, rule-of-thumb | Faster approximation |
| `imse-rot` | Integrated MSE-optimal, ROT | Faster approximation |
| `ce-dpi` | Coverage error optimal, DPI | Minimizes interval coverage error |
| `ce-rot` | Coverage error optimal, ROT | Inference, faster |

On a grid, `lpbwselect` and `kdbwselect` default to `mse-dpi`. The estimators `lprobust` and `kdrobust` default to `imse-dpi` there. For local linear fits, the coverage-error bandwidth typically shrinks faster and is smaller in large samples. There is no fixed ordering.

```stata
// Compare methods
lpbwselect mpg weight, bwselect(all)
// Compare the bandwidths at each evaluation point.
```

---

## Common Use Cases

### Non-Linear Relationships (vs Parametric)

```stata
webuse nlswork, clear

// Non-parametric age-wage profile
keep if !missing(ln_wage, age)
lprobust ln_wage age, genvars

// Compare to quadratic
gen age2 = age^2
reg ln_wage age age2
predict wage_quad

twoway (line lprobust_tau_bc lprobust_eval, lcolor(navy)) ///
       (line wage_quad age, sort lcolor(maroon) lpattern(dash)), ///
       legend(order(1 "Non-parametric" 2 "Quadratic"))
```

### Regression Discontinuity Visualization

```stata
// Non-parametric fit on each side of cutoff
lprobust y x if x < 0, genvars
rename lprobust_tau_bc fit_left
rename lprobust_eval eval_left
drop lprobust_*

lprobust y x if x >= 0, genvars
rename lprobust_tau_bc fit_right
rename lprobust_eval eval_right

twoway (scatter y x, msize(tiny) mcolor(gs12)) ///
       (line fit_left eval_left, lcolor(navy)) ///
       (line fit_right eval_right, lcolor(navy)), ///
       xline(0, lpattern(dash)) legend(off)
```

### Heterogeneous Treatment Effects

```stata
// Estimate conditional means for treated and control on one shared grid,
// so that row k of each fit is at the same point x_grid[k]
summarize x
range x_grid `r(min)' `r(max)' 30

lprobust y x if treatment==1, eval(x_grid) genvars
rename lprobust_tau_bc y1_fit
drop lprobust_*

lprobust y x if treatment==0, eval(x_grid) genvars
rename lprobust_tau_bc y0_fit

// Treatment effect function
gen te_estimate = y1_fit - y0_fit
line te_estimate x_grid
```

### Distribution Comparison

```stata
sysuse auto, clear

summarize price, meanonly
range grid `r(min)' `r(max)' 20
kdrobust price if foreign==0, eval(grid) genvars
rename kdrobust_tau_bc density_domestic
rename kdrobust_se_rb se_domestic
drop kdrobust_*

kdrobust price if foreign==1, eval(grid) genvars
rename kdrobust_tau_bc density_foreign
rename kdrobust_se_rb se_foreign

gen density_diff = density_foreign - density_domestic
gen se_diff = sqrt(se_domestic^2 + se_foreign^2)
gen ci_lower = density_diff - <critical_value>*se_diff
gen ci_upper = density_diff + <critical_value>*se_diff

twoway (rarea ci_lower ci_upper kdrobust_eval, fcolor(gs14) lwidth(none)) ///
       (line density_diff kdrobust_eval, lcolor(navy)) ///
       (function y = 0, range(kdrobust_eval) lpattern(dash)), ///
       legend(order(2 "Difference" 1 "Confidence interval"))
```

### Plotting residuals against residuals

This plot describes a residual association. With a nonlinear curve, removing linear predictions from both variables generally does not recover the partial linear model.

```stata
sysuse auto, clear

// Partial out covariates from both Y and X
keep if !missing(mpg, weight, foreign, rep78)
reg mpg foreign rep78
predict mpg_resid, residuals
reg weight foreign rep78
predict weight_resid, residuals

// Non-parametric regression on residuals
lprobust mpg_resid weight_resid, plot
```

---

## Troubleshooting

**Insufficient observations near evaluation point:**
```stata
lprobust y x, neval(20)         // fewer eval points
lprobust y x, interior          // treat all points as interior
// Or manually increase bandwidth
lpbwselect y x, bwselect(imse-dpi)
matrix widths = e(bws)
local h_opt = widths[1,2]
lprobust y x, h(`=1.5*`h_opt'')
```

**Erratic estimates near boundaries:**
```stata
lprobust y x, kernel(triangular)   // better boundary properties
lprobust y x, interior             // keeps boundary points
// Or trim to interior
summarize x, detail
lprobust y x if x >= `r(p5)' & x <= `r(p95)'
```

**Slow with large N:**
```stata
lprobust y x, neval(20)            // fewer evaluation points
lprobust y x, bwselect(imse-rot)   // ROT faster than DPI
```

---

## Stored Results

All four commands store `e(N)`, `e(kernel)` and `e(bwselect)`.

| Command | Other results |
|---------|---------------|
| `kdrobust`, `lprobust` | `e(level)` and `e(Result)` with evaluation point, bandwidths h and b, counts, estimates, standard errors and interval limits |
| `lpbwselect` | `e(bws)` with evaluation point, h and b |
| `kdbwselect` | `e(eval)` with points and `e(bws)` with h and b |
| `lprobust`, `lpbwselect` | `e(vce_type)` with variance estimator |

## Quick Reference

```stata
// Kernel density
kdrobust varname [if] [in] [, eval() h() b() kernel() bwselect() level() plot genvars]

// Density bandwidth selection
kdbwselect varname [if] [in] [, eval() kernel() bwselect()]

// Local polynomial regression
lprobust depvar indepvar [if] [in] [, eval() p() deriv() h() b() kernel() ///
    bwselect() vce() level() plot genvars]

// LP bandwidth selection
lpbwselect depvar indepvar [if] [in] [, eval() p() deriv() kernel() bwselect() vce()]
```

## References

- Calonico, Cattaneo, & Farrell (2019). "nprobust: Nonparametric Kernel-Based Estimation and Robust Bias-Corrected Inference." *Journal of Statistical Software*, 91(8).
- Package website: https://nppackages.github.io/nprobust/
- Related: `rdrobust` (RD designs), `lpdensity` (local polynomial density)
