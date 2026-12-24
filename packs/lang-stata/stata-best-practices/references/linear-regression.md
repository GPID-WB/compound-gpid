# Linear Regression in Stata

## The `regress` Command

The slope in an additive linear model is the predicted change for a
one-unit increase with other predictors fixed. Interactions change this
interpretation. Choose the confidence level in percent for the last fit.

```stata
sysuse auto, clear
regress price mpg weight foreign
regress price mpg weight, beta           // Standardized coefficients
regress price mpg weight, noconstant     // Suppress constant
regress price mpg weight, level(<confidence_level>)      // Confidence level as a percentage
```

### Collinearity Detection

Inspect omitted terms and variance inflation factors. A large value indicates less independent variation in a predictor. Its importance depends on the precision needed.

```stata
estat vif
```

## Post-Estimation Commands

### Fitted Values and Diagnostics

```stata
regress price mpg weight foreign

predict price_hat                // Fitted values
predict residuals, residuals     // Residuals (y - yhat)
predict std_res, rstandard       // Standardized residuals
predict stud_res, rstudent       // Studentized (jackknifed) residuals
predict se_pred, stdp            // SE of prediction
predict se_fcst, stdf            // SE of forecast (includes residual variance)
predict cooksd, cooksd           // Cook's distance
predict leverage, leverage       // Hat values (leverage)
```

### Marginal Effects

```stata
regress wage c.education##c.experience i.gender

margins, dydx(education)                              // Average marginal effect
margins, at(education=(12 16 20))                     // Predictions at values
margins gender                                         // Predictive margins by category
margins, dydx(education) at(experience=(5 10 15))     // Effect varies with experience
marginsplot                                            // Visualize
```

### Diagnostic Tests

Run after a conventional fit with an intercept.

```stata
estat vif                 // Variance Inflation Factors
estat hettest             // Breusch-Pagan test (H0: homoskedasticity)
estat imtest, white       // White's test for heteroskedasticity
estat ovtest              // Ramsey RESET test (added powers of fitted values have zero coefficients)
```

### Storing and Comparing Models

```stata
regress price mpg weight foreign
estimates store model1
regress price mpg weight
estimates store model2
estimates table model1 model2, se stats(N r2 r2_a)
```

For an alternative display with the `estout` package use the same stored models.

```stata
esttab model1 model2, se stats(N r2 r2_a) title("Price Models")
```

### Accessing Stored Results

```stata
ereturn list              // List all stored results
display e(r2)             // R-squared
matrix list e(b)          // Coefficient vector
```

## Robust Standard Errors

On a fixed sample, changing the variance calculation leaves the least
squares coefficients unchanged. Use robust inference for independent
observations with unequal error variances. HC2 and HC3 adjust for leverage.

```stata
regress wage education experience, vce(robust)
// Also called Huber-White or sandwich estimators
```

```stata
regress y x, vce(hc2)
regress y x, vce(hc3)
```

## Clustered Standard Errors

Allow errors to be related within schools if schools are independent.
With few independent groups, ordinary cluster inference can be unreliable.
For two-way clustering, consider both dimensions and their overlap.

```stata
regress test_score hours_studied class_size, vce(cluster school_id)
```

```stata
* Installed once, interactively, into repado (see stata-shared): reghdfe
reghdfe wage education experience, absorb(i.firm_id i.year) vce(cluster firm_id year)
```

## Weighted Regression

Frequency weights count identical observations. Analytic weights can
represent precision, such as group sizes when group means have variance
inversely proportional to size. Probability weights reflect inclusion in
a sample. The survey example assumes independent sampling. Specify actual
strata and sampling units for a complex survey.

```stata
regress outcome predictor [aweight=n]
regress outcome predictor [pweight=survey_weight]
svyset [pweight=survey_weight]
svy: regress outcome predictor
```

## Instrumental Variables Regression

An excluded instrument must predict the endogenous regressor after controls
and be unrelated to the structural error. Justify the exclusion of a direct
effect. Included exogenous controls are also instruments. Use a joint
estimator to account for the first stage in the standard errors.

### Two-stage least squares

```stata
ivregress 2sls wage experience (education = parent_ed), first
// first: Shows first-stage regression

// Multiple instruments
ivregress 2sls wage experience (education = parent_ed sibling_ed)

// Multiple endogenous variables
ivregress 2sls y x1 (x2 x3 = z1 z2 z3)
```

### Other Estimators

With extra instruments the choice of estimator can change the slope.

```stata
ivregress liml wage experience (education = parent_ed sibling_ed), first
ivregress gmm wage experience (education = parent_ed sibling_ed), wmatrix(robust)
```

### IV Diagnostics

```stata
ivregress 2sls wage experience (education = parent_ed sibling_ed), first

estat firststage       // First-stage F and Stock-Yogo values (homoskedastic errors only)
estat endogenous       // Durbin-Wu-Hausman test (H0: variable is exogenous)
estat overid           // joint restrictions with extra instruments
```

For one endogenous variable with unequal variances or clustered errors,
see `weakivtest` and its effective F in [ivreg2](../packages/ivreg2.md).
A high first-stage statistic alone cannot establish instrument validity.

## Testing Coefficients

```stata
regress wage education experience age

test education                        // H0: beta_education = 0
test education = 0.5                  // H0: beta = specific value
test education experience             // Joint test: both = 0
test education = experience           // H0: equal coefficients
test (education = experience) (age = 0)  // Multiple restrictions
```

```stata
lincom education + experience         // Sum of coefficients
lincom education - experience         // Difference
lincom 2*education + 3*experience     // Weighted combination
lincom _cons + 10*education           // Prediction at education=10, experience=age=0
```

### Nonlinear Functions

Check that the denominator is well away from zero before using a ratio.

```stata
regress y x1 x2
nlcom _b[x1]/_b[x2]                  // Ratio of coefficients
nlcom exp(_b[x1])                     // Exponentiated coefficient
nlcom (ratio: _b[x1]/_b[x2]) (product: _b[x1]*_b[x2])  // Multiple
```

```stata
testnl _b[x1]/_b[x2] = 1            // H0: ratio = 1
```

## Interaction Terms

`i.` marks a categorical variable, `c.` a continuous one. Use `#` for an
interaction and `##` to include the main effects too. The gender examples
assume codes 0 and 1.

### Continuous by continuous

```stata
regress wage c.education##c.experience
// Effect of education: beta1 + beta3*experience

margins, dydx(education) at(experience=(5 10 15 20))
marginsplot
```

### Categorical by continuous

```stata
regress wage i.gender##c.education
// Allows different slopes per gender
// beta3 = difference in returns to education between groups

margins gender, at(education=(8(2)20))
marginsplot    // Separate slopes per gender
```

### Two categorical variables

```stata
regress wage i.gender##i.region
margins gender#region
```

### Reference categories

```stata
regress wage ib3.education_cat          // Category 3 as reference
regress wage ib(first).region
regress wage ib(last).region
```

### Testing interactions

```stata
regress wage i.gender##c.education
test 1.gender#c.education               // Is interaction significant?

regress wage i.region##c.education
testparm i.region#c.education            // Joint test of all interaction terms
```

```stata
quietly regress wage i.gender##c.education
quietly summarize education if e(sample), meanonly
generate double education_c = education - r(mean)
regress wage i.gender##c.education_c
// Gender coefficient at mean education in the estimation sample
```

## Regression Diagnostics

### Visual Diagnostics

Run after the price model with mpg, weight and foreign. First create
the residuals using `predict residuals if e(sample), residuals`.

```stata
rvfplot                    // Residual vs fitted (check linearity + homoskedasticity)
rvpplot mpg                // Residual vs predictor
avplot mpg                 // Added-variable plot (partial regression)
avplots                    // All added-variable plots
cprplot mpg                // Component-plus-residual (check linearity)
lvr2plot                   // Leverage vs residual-squared
qnorm residuals            // Q-Q plot for normality
histogram residuals, normal
```

### Statistical Tests

```stata
estat hettest
estat imtest, white
estat ovtest
estat vif
swilk residuals if e(sample)
```

### Influential Observations

Start from the fitted regression. Investigate high influence before changing the sample. Report sensitivity to any exclusions.

```stata
predict double influence if e(sample), cooksd
predict double hat if e(sample), leverage
predict double rstud if e(sample), rstudent
summarize influence hat rstud, detail
dfbeta
```
