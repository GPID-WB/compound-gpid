# Nonparametric methods in Stata

## Density estimation with kdensity

A bandwidth specifies the amount of smoothing. Compare two choices in the units of price. Check whether a peak persists. For group comparisons hold the bandwidth and grid fixed.

```stata
kdensity price, bwidth(500) normal
kdensity price, bwidth(2000) normal
```

```stata
summarize price, meanonly
range grid `r(min)' `r(max)' 100
kdensity price if foreign == 0, at(grid) bwidth(500) generate(domestic) nograph
kdensity price if foreign == 1, at(grid) bwidth(500) generate(imported) nograph
twoway (line domestic grid, sort) (line imported grid, sort)
```

## Nonparametric tests for paired data

Use paired differences when each row records both measurements. For a signed-rank test of location, check the assumption of symmetry of differences. The sign test uses just the direction of nonzero differences.

```stata
signrank mpg1 = mpg2
generate double diff = mpg1 - mpg2
signrank diff = 0
signtest mpg1 = mpg2
```

## Nonparametric tests for independent samples

A rank-sum test compares distributions. A shift interpretation needs additional assumptions about their shapes. For `porder`, a tie contributes half. For example, one win and nine ties give (1 + 9/2)/10 = 0.55.

```stata
ranksum price, by(foreign)
ranksum mpg, by(foreign) porder
kwallis price, by(rep78)
```

## Nonparametric correlations

Use a common sample to compare rank correlations. With `pw`, Spearman correlations can use different rows for different pairs.

```stata
spearman price mpg
ktau price mpg
spearman price mpg weight length, pw stats(rho obs p)
```

## Lowess smoothing

Compare two fractions of the sample used in each neighborhood. Sort the plotted line by the predictor so the graph does not trace the input order.

```stata
lowess mpg weight, bwidth(0.3) generate(local_fit) nograph
lowess mpg weight, bwidth(0.9) generate(wide_fit) nograph
twoway (scatter mpg weight) (line local_fit weight, sort) (line wide_fit weight, sort)
```

## Nonparametric regression

The first variable from `lpoly, generate()` holds predictor values. The second holds fitted outcomes. The rows form an evaluation grid and may have no connection with the original observation on the same row.

```stata
lpoly mpg weight, degree(1) generate(weight_fit mpg_fit) nograph
twoway (scatter mpg weight) (line mpg_fit weight_fit, sort)
```

Use `npregress kernel` for predictions on the observed data. Use `estimator(constant) noderivative` for a local constant fit. With derivatives Stata switches to local linear. The default is local linear. These commands give point estimates. For uncertainty see `help npregress kernel` and the bootstrap options.

```stata
npregress kernel mpg weight
predict mpg_np
npregress kernel mpg weight length
margins, dydx(weight length)
```

## Bootstrap methods

For a sample of independent complete pairs, resample pairs together. For clustered observations resample whole clusters. See [bootstrap-simulation.md](bootstrap-simulation.md) for panel identifiers and custom statistics.

```stata
version 19
set seed 12345
assert !missing(price, mpg)
bootstrap r(rho), reps(1000): spearman price mpg
estat bootstrap, percentile
```

```stata
// Cluster bootstrap
bootstrap, reps(500) seed(12345) cluster(idcode): regress ln_wage age tenure

// Stratified bootstrap
bootstrap, reps(1000) seed(12345) strata(foreign): regress mpg weight
```

## Quantile regression

`qreg` estimates the conditional median by default. Each slope describes a conditional quantile, so a difference in slopes across quantiles need not describe changes for particular people.

```stata
qreg price mpg weight
qreg price mpg weight, quantile(0.25)
qreg price mpg weight, quantile(0.75) vce(robust)
```

For independent rows, use `bsqreg` to resample one quantile. Use `sqreg` for a joint comparison across quantiles. The number of draws here illustrates the commands.

```stata
version 19
set seed 195
bsqreg price mpg weight, quantile(0.25) reps(500)
sqreg price mpg weight, quantiles(0.25 0.5 0.75) reps(500)
test [q25]mpg = [q50]mpg = [q75]mpg
```

### Plotting conditional quantiles

```stata
foreach q in 25 50 75 {
    qreg price weight, quantile(`=`q'/100') vce(robust)
    predict double pred_`q', xb
}
twoway (scatter price weight) (line pred_25 pred_50 pred_75 weight, sort)
```

## Median tests

Inspect ties at the pooled median. Decide how to count them before running the test.

```stata
median price, by(foreign) medianties(drop)
```
