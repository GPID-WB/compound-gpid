# GMM Estimation in Stata

## The `gmm` Command

Generalized method of moments (GMM) fits parameters by bringing sample
moments close to zero. A moment here is the sample average of an
instrument times a residual. Run the examples separately unless indicated.

### Parameter Notation

Include `_cons` in the linear combination to fit an intercept.
The instrument list gets a constant by default. Compare these two fits.

```stata
gmm (y - {b0} - {b1}*x1 - {b2}*x2), instruments(x1 x2) onestep
scalar slope = _b[/b1]
gmm (y - {xb: x1 x2 _cons}), instruments(x1 x2) onestep
assert reldif(slope, _b[xb:x1]) < 1e-6
```

## Linear IV via GMM

Suppose family income is endogenous. Under the assumed exclusion,
rent predicts income and has no direct effect on the outcome. Including
income itself as an instrument would impose the very restriction in doubt.

```stata
gmm (hsngval - {xb: faminc price _cons}), ///
    instruments(price rent) winitial(identity) onestep
scalar income_slope = _b[xb:faminc]
ivregress gmm hsngval price (faminc = rent)
assert reldif(income_slope, _b[faminc]) < 1e-6
```

For ordinary least squares (OLS), use all regressors as instruments.

```stata
gmm (price - {xb: mpg weight foreign _cons}), ///
    instruments(mpg weight foreign) onestep
scalar gmm_slope = _b[xb:mpg]
regress price mpg weight foreign
assert reldif(gmm_slope, _b[mpg]) < 1e-6
```

## Nonlinear GMM

### Poisson via GMM

For a count with a log link the score equations use the count minus its
fitted mean. Compare the slope with Poisson on the same observations.

```stata
gmm (y - exp({xb: x1 x2 _cons})), instruments(x1 x2) onestep vce(robust)
scalar gmm_slope = _b[xb:x1]
poisson y x1 x2, vce(robust)
assert reldif(gmm_slope, _b[x1]) < 1e-5
```

## Multiple Equations

Name each equation to assign its own instruments.

```stata
gmm (first: y - {xb1: x1 x2 _cons}) ///
    (second: pcturban - {xb2: rent faminc region _cons}), ///
    instruments(first: x1 z1) instruments(second: rent faminc region) ///
    onestep winitial(identity)
```

## Weighting Matrices

`winitial()` weights the first fit. `wmatrix()` chooses how to update
those weights using residuals. `vce()` controls how uncertainty is estimated.
Match these choices to the sampling design. For example, for independent
companies with repeated observations use `wmatrix(cluster company)` and
`vce(cluster company)` together.

## One-Step vs Two-Step vs Iterated

Two steps are the default. With extra instruments the weighting choice
can change the coefficients. Here x2 is endogenous and x1 is exogenous.

```stata
foreach method in onestep twostep igmm {
    gmm (y - {xb: x1 x2 _cons}), instruments(x1 z1 z2) `method'
    estimates store `method'
}
estimates table onestep twostep igmm, b se
```

## Specification Tests

### Hansen's J Test (Overidentification)

With more independent moments than parameters, test the joint restrictions
after the two-step fit. A small p-value casts doubt on the model or instruments.
A large one cannot establish validity. Read the results before another
command replaces them.

```stata
gmm (y - {xb: x1 x2 _cons}), instruments(x1 z1 z2) twostep wmatrix(robust)
estat overid
display "J = " r(J) ", p = " r(J_p)
```

For a subset test in a linear model see `orthog()` in
[ivreg2](../packages/ivreg2.md).

### Instrument Relevance

For one endogenous regressor, compare the effective F from `weakivtest`
with its own critical values. The packages `weakivtest` and `avar` must
be installed. Use the same controls and sample as in the outcome equation.

```stata
ivregress 2sls mpg (price = length turn headroom) weight foreign, vce(robust)
estat firststage
weakivtest
```

```stata
ivregress 2sls mpg weight foreign (price = length turn headroom), vce(robust)
regress price length turn headroom weight foreign if e(sample), vce(robust)
test length turn headroom
```

## Dynamic Panel GMM (xtabond2)

With `xtset id year`, assume w and k are strictly exogenous and the
level errors have no serial correlation. For the system fit also justify
the level moments, including orthogonality of lagged changes to unit effects.
`noleveleq` drops the levels equation. Restricting only `iv()` leaves it in.
For common shocks see [year effects in xtabond2](../packages/xtabond2.md#difference-gmm-arellano-bond).

```stata
xtabond2 n L.n w k, gmm(n, lag(2 3) collapse) iv(w k) noleveleq robust
estimates store diff_gmm
xtabond2 n L.n w k, gmm(n, lag(2 3) collapse) iv(w k) robust
estimates store sys_gmm
estimates table diff_gmm sys_gmm, b se stats(N N_g j ar2p hansenp)
```

Check the instrument count and second-order serial correlation in the
differenced errors. See [xtabond2](../packages/xtabond2.md) for the assumptions.

## GMM vs 2SLS/IV

With exactly as many independent instruments as coefficients, linear GMM
and two-stage least squares give the same coefficients on the same sample.
Here three excluded instruments for one endogenous regressor allow a difference.

```stata
// 2SLS
ivregress 2sls mpg (price = length turn headroom) weight foreign, robust
estimates store tsls

// GMM (efficient under heteroskedasticity)
ivregress gmm mpg (price = length turn headroom) weight foreign, wmatrix(robust)
estimates store gmm_iv

estimates table tsls gmm_iv, b(%9.4f) se stats(N)
```

## Conditional Moment Restrictions

If the conditional mean of the error given weight and length is zero, the squared length can also serve as an instrument, provided the moment exists.

```stata
// E[e|Z]=0 implies E[h(Z)*e]=0 for any h()
gen length2 = length^2
gmm (mpg - {xb: price weight _cons}), ///
    instruments(weight length length2) twostep wmatrix(robust)
```

## Troubleshooting

Check the rank of the instruments and the scale of the variables before
changing the optimizer. For a nonlinear fit, try several feasible starting
values with `from()` and compare the final objective and coefficients.
