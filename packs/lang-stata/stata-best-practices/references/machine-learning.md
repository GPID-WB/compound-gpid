# Machine learning in Stata

## Lasso regression

Lasso shrinks coefficients toward zero and can remove predictors. The penalty is called lambda. Cross-validation chooses it by measuring error on rows left out of each fit. For prediction, split off a test set before this step. The first examples assume only training rows are in memory.

```stata
version 19
set seed 12345

// Linear lasso
lasso linear price mpg weight length headroom trunk gear_ratio ///
    turn displacement

// Logistic lasso for binary outcomes
lasso logit foreign mpg weight length headroom trunk gear_ratio ///
    turn displacement

// Poisson lasso for count data
lasso poisson count_var predictor1 predictor2 predictor3
```

### Viewing lasso results

```stata
version 19
set seed 12345
lasso linear price mpg weight length headroom trunk gear_ratio

lassocoef                         // An x marks a selected term
lassocoef, display(coef, penalized)
lassocoef, display(coef, standardized)
lassoknots                        // Changes along the penalty path
cvplot
predict price_pred                // At the selected penalty
```

### Choosing a penalty

The first fit uses five folds. The second uses an adaptive penalty and the third a plug-in rule. Inspect the fit before using it. If the minimum lies at the edge of the search grid, examine the path and the range of penalties.

```stata
version 19
set seed 12345
lasso linear price mpg weight length headroom, selection(cv, folds(5))
display e(lambda_sel)
cvplot
lasso linear price mpg weight length headroom, selection(adaptive)
lasso linear price mpg weight length headroom, selection(plugin)
```

The community command `cvlasso` from `lassopack` has its own stored results. Check the installed command before using its selected penalty.

```stata
which cvlasso
cvlasso price mpg weight length, nfolds(5) seed(12345)
display e(lopt)
```

## Elastic net regression

Elastic net combines absolute and squared penalties. Moving alpha closer to one puts more weight on the absolute penalty. Compare candidates with the same validation scheme. This example permits a minimum at the boundary of the grid. Check the chosen value.

```stata
version 19
set seed 321
elasticnet linear price mpg weight length, alpha(0.1 0.5 0.9) ///
    selection(cv, alllambdas gridminok)
lassocoef
```

## Cross-validation

For independent rows, assign random folds once. Score each row only when held out. The pooled mean squared error weights rows equally even when fold sizes differ. Split by person for repeated observations, or by time for forecasting.

```stata
version 19
set seed 12345
assert !missing(price, mpg, weight)
generate double u = runiform()
xtile fold = u, nquantiles(5)
generate double squared_error = .
forvalues k = 1/5 {
    quietly regress price mpg weight if fold != `k'
    predict double pred if fold == `k', xb
    replace squared_error = (price - pred)^2 if fold == `k'
    drop pred
}
assert !missing(squared_error)
summarize squared_error, meanonly
display r(mean)
```

## Variable selection and inference

For a prespecified coefficient, `dsregress` selects controls using models for both the outcome and the variable of interest. Valid inference still needs assumptions on the model and sampling. A causal reading needs separate identification assumptions.

```stata
// Interested in effect of foreign on price; uncertain about controls
dsregress price foreign, controls(mpg weight length headroom trunk ///
    gear_ratio turn displacement)
lassoinfo
```

```stata
version 19
set seed 12345

// A refit describes the selected model. Its OLS standard errors ignore selection.
// For inference on a prespecified effect, see dsregress above.
lasso linear price mpg weight length headroom trunk
local selected `e(allvars_sel)'
lassogof, postselection
regress price `selected'
```

## Random forests

The community package `rforest` depends on Java. Check compatibility before use. The tested version saves variable importance in `e(importance)` and an error from cases left out of individual trees in `e(OOB_Error)`. Inspect the installed help before interpreting its units.

## Train and test splits

Use the same eligible sample for comparing methods. Fit transformations on the training rows and apply them unchanged to the other rows. Keep the last split separate until the model and tuning choices are fixed.

## Prediction and evaluation

### Continuous outcomes

Here the benchmark for out-of-sample R-squared is the training mean. The score is one minus the ratio of the model's squared error to that benchmark's squared error on the same test rows. It can be negative. A squared correlation misses a constant prediction error.

```stata
version 19
set seed 42
assert !missing(price, mpg, weight, length, headroom, trunk)
generate byte train = runiform() <= 0.8
summarize price if train, meanonly
local baseline = r(mean)
lasso linear price mpg weight length headroom trunk if train, selection(cv)
predict double price_pred if !train
assert !missing(price_pred) if !train
generate double loss = (price - price_pred)^2 if !train
generate double benchmark = (price - `baseline')^2 if !train
summarize loss, meanonly
scalar mse = r(mean)
display "Root mean squared error = " sqrt(mse)
summarize benchmark, meanonly
assert r(N) > 0 & r(mean) > 0 & r(mean) < .
display "Test R-squared = " 1 - mse/r(mean)
```

### Binary outcomes

Compare the area under the receiver operating characteristic curve on the validation rows. It measures ranking. In this simulation of appointment attendance, replace `<selected_model>` with the name chosen on the validation rows before scoring the test rows. The Brier score averages squared probability errors, with smaller values indicating better predictions.

```stata
version 19
set seed 2024
clear
set obs 1200
generate double wait_days = runiform(0, 30)
generate double distance = runiform(0, 12)
generate byte reminder = runiform() < .5
generate byte attended = runiform() < invlogit(1 - .06*wait_days - .1*distance + reminder)
local features wait_days distance reminder
generate double random = runiform()
generate byte sample = cond(random <= 0.6, 1, cond(random <= 0.8, 2, 3))
quietly logit attended `features' if sample == 1
estimates store logit_full
quietly lasso logit attended `features' if sample == 1, selection(cv)
estimates store lasso_cv
foreach model in logit_full lasso_cv {
    estimates restore `model'
    predict double p_`model' if sample == 2, pr
    assert inrange(p_`model', 0, 1) if sample == 2
    roctab attended p_`model' if sample == 2
}
estimates restore <selected_model>
predict double prob_test if sample == 3, pr
assert inrange(prob_test, 0, 1) if sample == 3
roctab attended prob_test if sample == 3, graph
generate double brier = (attended - prob_test)^2 if sample == 3
summarize brier
```

### High-dimensional example

Here only five of the fifty predictors enter the simulated outcome. Compare selection with that known set, then compare test errors on the same fifty observations.

```stata
version 19
// Simulate: 50 predictors, only 5 truly relevant
clear
set seed 1234
set obs 200
generate y = rnormal()
forvalues i = 1/5 {
    generate x`i' = rnormal()
    replace y = y + `i' * x`i' / 10
}
forvalues i = 6/50 {
    generate x`i' = rnormal()
}

generate train = (_n <= 150)
lasso linear y x1-x50 if train, selection(cv)
lassocoef   // Compare selected variables with x1-x5

// Compare to OLS on test set
predict y_lasso if !train
generate mse_lasso = (y - y_lasso)^2 if !train

quietly regress y x1-x50 if train
predict y_ols if !train
generate mse_ols = (y - y_ols)^2 if !train

summarize mse_lasso mse_ols
```
