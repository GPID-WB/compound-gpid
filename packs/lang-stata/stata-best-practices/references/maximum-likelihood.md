# Maximum Likelihood Estimation in Stata

## The ml Command Framework

Start with a model that has a built-in estimator. Fit both to the same
observations and compare the coefficients and log likelihood. A match on
the likelihood alone can hide a sign error in a parameter.

## ML Evaluator Methods

A likelihood evaluator is a program that scores a proposed set of coefficients.
With `lf`, Stata passes the linear predictions to the program. With `lf0`,
the program obtains them from the coefficient vector using `mleval`.
Both return one log likelihood per observation. Run each example once
in a new session.

### Method lf0

```stata
program define binary0
    version 19
    args todo b contribution
    tempvar index
    mleval `index' = `b', eq(1)
    quietly replace `contribution' = ln(invlogit((2*$ML_y1 - 1)*`index'))
end
sysuse nlsw88, clear
ml model lf0 binary0 (union = grade tenure south)
ml maximize
```

### Method lf1

When requested, also return the score, the derivative of each contribution with respect to its linear prediction.

```stata
program define binary1
    version 19
    args todo b contribution score
    tempvar index
    mleval `index' = `b', eq(1)
    quietly replace `contribution' = ln(invlogit((2*$ML_y1 - 1)*`index'))
    if `todo' quietly replace `score' = $ML_y1 - invlogit(`index')
end
sysuse nlsw88, clear
ml model lf1 binary1 (union = grade tenure south)
ml maximize
```

### Method d0, d1, d2 (General Form)

Here `mlsum` returns one total. See `help ml` for supplying a gradient with `d1` and second derivatives with `d2`.

```stata
program define binary_d0
    version 19
    args todo b total
    tempvar index
    mleval `index' = `b', eq(1)
    mlsum `total' = ln(invlogit((2*$ML_y1 - 1)*`index'))
end
sysuse nlsw88, clear
ml model d0 binary_d0 (union = grade tenure south)
ml maximize
```

## Writing Likelihood Functions

Use `double` for intermediate calculations. Work with log probabilities
directly when possible. For example, `lnnormal(-x)` avoids subtracting a
probability very close to one from one.

## Starting Values

The linear example below starts at the least squares solution. The last
entry is the log of the estimated standard deviation. Match the order of
the equations and coefficients before using `ml init ..., copy`.

## Constrained Optimization

A log standard deviation allows any real starting value and keeps the
standard deviation positive. For a linear restriction, compare the two
fits below. Run this after the probit example, on its data.

```stata
constraint define 1 foreign = 0
ml model lf myprobit (expensive = mpg weight foreign)
ml maximize
estimates store unrestricted
ml model lf myprobit (expensive = mpg weight foreign), constraints(1)
ml maximize
estimates store restricted
lrtest unrestricted restricted
```

## Standard Errors and Variance-Covariance

```stata
matrix V = e(V)          // Variance-covariance matrix
matrix list V
```

For a model with independent groups and dependence within each group,
specify `vce(cluster group_id)` on `ml model` with an observation-level
evaluator. Check that the group identifier covers the estimation sample.

## Likelihood Ratio Tests

For nested models with the usual likelihood assumptions, `lrtest` above
uses twice the difference in maximized log likelihoods. The restriction
removes one free coefficient. A boundary restriction, such as zero variance,
can change the reference distribution.

## Post-Estimation and ml display

Use `ml display` to see the estimates again. Run the following after the
linear example, before replacing the fit with `regress`.

```stata
* After the myols model below, the first equation predicts price.
predict double fitted, xb
generate double resid = price - fitted if e(sample)
predictnl double sigma = exp([lnsigma]_cons), se(sigma_se)
```

## Complete Examples

### Linear Regression via ML

```stata
capture program drop myols
if _rc & _rc != 111 exit _rc          // 111: the program was not defined yet
program define myols
    version 19
    args lnf xb lnsigma
    quietly {
        tempvar y sigma
        generate double `y' = $ML_y1
        generate double `sigma' = exp(`lnsigma')
        replace `lnf' = -0.5 * (ln(2*_pi) + 2*`lnsigma' + ///
                                ((`y' - `xb')/`sigma')^2)
    }
end

sysuse auto, clear

* Use OLS for starting values
quietly regress price mpg weight foreign
matrix b_start = e(b), ln(sqrt(e(rss)/e(N)))

ml model lf myols (price = mpg weight foreign) (lnsigma:)
ml init b_start, copy
ml maximize

* Transform sigma back from log scale
nlcom (sigma: exp([lnsigma]_cons))

* Compare with built-in
regress price mpg weight foreign
```

### Probit via ML

```stata
capture program drop myprobit
if _rc & _rc != 111 exit _rc          // 111: the program was not defined yet
program define myprobit
    version 19
    args lnf xb
    quietly {
        tempvar y
        generate double `y' = $ML_y1
        replace `lnf' = lnnormal((2*`y' - 1)*`xb')
    }
end

sysuse auto, clear
generate byte expensive = price > 6000 if !missing(price)

ml model lf myprobit (expensive = mpg weight foreign)
ml maximize

* Compare with built-in
probit expensive mpg weight foreign
```

### Probit with Analytical Gradient (lf1)

```stata
capture program drop myprobit_d1
if _rc & _rc != 111 exit _rc          // 111: the program was not defined yet
program define myprobit_d1
    version 19
    args todo b lnf score
    tempvar xb sign z
    mleval `xb' = `b', eq(1)
    quietly {
        generate double `sign' = 2*$ML_y1 - 1
        generate double `z' = `sign' * `xb'
        replace `lnf' = lnnormal(`z')
        if `todo' replace `score' = `sign' * exp(lnnormalden(`z') - `lnf')
    }
end

sysuse auto, clear
generate byte expensive = price > 6000 if !missing(price)
ml model lf1 myprobit_d1 (expensive = mpg weight foreign)
ml maximize
```

### Tobit (Censored Regression)

```stata
capture program drop mytobit
if _rc & _rc != 111 exit _rc          // 111: the program was not defined yet
program define mytobit
    version 19
    args lnf xb lnsigma
    quietly {
        tempvar y sigma z
        generate double `y' = $ML_y1
        generate double `sigma' = exp(`lnsigma')
        generate double `z' = (`y' - `xb') / `sigma'

        * Censored at 0: ln(Phi(-xb/sigma)); Uncensored: normal density
        replace `lnf' = lnnormal(-`xb'/`sigma') if `y' == 0
        replace `lnf' = -0.5 * (ln(2*_pi) + 2*`lnsigma' + `z'^2) if `y' > 0
    }
end

sysuse auto, clear
replace price = max(0, price - 4000) if !missing(price)

ml model lf mytobit (price = mpg weight) (lnsigma:)
ml maximize

* Compare: tobit price mpg weight, ll(0)
```

### Poisson Regression

```stata
capture program drop mypoisson
if _rc & _rc != 111 exit _rc          // 111: the program was not defined yet
program define mypoisson
    version 19
    args lnf xb
    quietly {
        tempvar y mu
        generate double `y' = $ML_y1
        generate double `mu' = exp(`xb')
        replace `lnf' = -`mu' + `y' * `xb' - lnfactorial(`y')
    }
end

clear
set seed 117
set obs 1600
generate double outreach = rnormal()
generate double months = 1 + 6*runiform()
generate double rate = exp(-1 + 0.4*outreach)
generate long events = rpoisson(months*rate)
ml model lf mypoisson (events = outreach, exposure(months))
ml maximize

scalar fitted_ll = e(ll)
poisson events outreach, exposure(months)
assert abs(fitted_ll - e(ll)) < 1e-5
```

### Negative Binomial

```stata
capture program drop mynbreg
if _rc & _rc != 111 exit _rc          // 111: the program was not defined yet
program define mynbreg
    version 19
    args lnf xb lnalpha
    quietly {
        tempvar y mu alpha m
        generate double `y' = $ML_y1
        generate double `mu' = exp(`xb')
        generate double `alpha' = exp(`lnalpha')
        generate double `m' = 1/`alpha'

        replace `lnf' = lngamma(`m' + `y') - lngamma(`m') - ///
                        lnfactorial(`y') + ///
                        `m' * ln(`m') + `y' * ln(`mu') - ///
                        (`m' + `y') * ln(`m' + `mu')
    }
end

clear
set seed 117
set obs 1600
generate double outreach = rnormal()
generate double months = 1 + 6*runiform()
generate double rate = exp(-1 + 0.4*outreach) * rgamma(2,0.5)
generate long events = rpoisson(months*rate)
ml model lf mynbreg (events = outreach, exposure(months)) (lnalpha:)
ml maximize
nlcom (alpha: exp([lnalpha]_cons))

scalar fitted_ll = e(ll)
nbreg events outreach, exposure(months)
assert abs(fitted_ll - e(ll)) < 1e-5
```

### Heckman Selection Model

The selection error conditional on the standardized outcome error has
mean rho times that error. This gives a plus sign inside the probability
of selection. Allow a missing outcome only for unselected observations.

```stata
capture program drop myheckman
if _rc & _rc != 111 exit _rc          // 111: the program was not defined yet
program define myheckman
    version 19
    args lnf xb1 xb2 lnsigma athrho
    quietly {
        tempvar y1 y2 sigma rho
        generate double `y1' = $ML_y1      // Selection equation
        generate double `y2' = $ML_y2      // Outcome equation
        generate double `sigma' = exp(`lnsigma')
        generate double `rho' = tanh(`athrho')

        tempvar z2 z3
        generate double `z2' = (`y2' - `xb2') / `sigma'
        generate double `z3' = (`xb1' + `rho'*`z2') / sqrt(1-`rho'^2)

        * Selected (y1=1, y2 observed)
        replace `lnf' = -0.5*ln(2*_pi) - `lnsigma' - 0.5*`z2'^2 + ///
                        lnnormal(`z3') if `y1' == 1
        * Not selected (y1=0)
        replace `lnf' = lnnormal(-`xb1') if `y1' == 0
    }
end
clear
set seed 98221
set obs 3000
generate double skill = rnormal()
generate double access = rnormal()
generate double shock = rnormal()
generate byte observed = 0.4*skill + 0.8*access + shock > 0
generate double score = 1 + 2*skill + 0.6*shock + 0.8*rnormal() if observed
assert !missing(observed, skill, access) & missing(score) == (observed == 0)
ml model lf myheckman (selection: observed = skill access) ///
    (outcome: score = skill) (lnsigma:) (athrho:), missing
ml maximize
scalar fitted_rho = tanh([athrho]_cons)
heckman score skill, select(observed = skill access)
assert abs(fitted_rho - e(rho)) < 1e-5
```

## Best Practices and Troubleshooting

Before maximizing, use `ml check` to exercise the evaluator and `ml search`
to look for feasible starting values. Investigate overflow, missing values
and unidentified parameters if the likelihood is flat. Check `e(converged)`
and rerun from different starts before trusting an unfamiliar model.
