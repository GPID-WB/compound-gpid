# Limited Dependent Variable Models in Stata

## Binary Outcome Models

### Logit and Logistic

For a one-unit increase in an additive predictor, `logit` reports the
change in log odds and `logistic` reports the odds ratio. With interactions
specify the values of the other predictors before interpreting a change.

```stata
logit union age grade south
logit, or                           // Redisplay as odds ratios
logistic union age grade south      // Directly reports odds ratios

// Factor variable notation for interactions
logit union c.age##i.south grade

// Robust and clustered SEs
logit union age grade south, robust
logit union age grade south, cluster(industry)
```

### Probit

Use predicted probabilities to compare links on the same scale.

```stata
probit union age grade south
```

## Censored and Truncated Models

### Tobit Regression

Censoring leaves a value at a boundary. Truncation removes the observation.
In the first example zero hours is a censoring point. In the second, scores
are bounded at both ends. These models assume a latent normal outcome
with constant error variance.

```stata
tobit hours age grade south, ll(0)          // Left-censored at 0
tobit test_score age education, ll(0) ul(100)  // Both sides
```

```stata
tobit hours age grade south, ll(0)
predict ystar, xb                           // Predicted latent variable
predict yexp, ystar(0,.)                    // Expected value of censored DV
predict prob_positive, pr(0,.)              // Pr(uncensored)
margins, dydx(*) predict(ystar(0,.))        // Marginal effects on E[y], y censored at 0
margins, dydx(*) predict(e(0,.))            // Marginal effects on E[y | y > 0]
```

## Ordered Outcome Models

Cut points separate ordered categories on a latent scale. Ordered logit
uses the same slopes across cumulative splits of the outcome. The
proportional odds test below applies to its own, simpler specification.

```stata
ologit health age grade i.race
ologit health age grade i.race, or          // Odds ratios

oprobit health age grade i.race
```

```stata
// Test proportional odds assumption
* Installed once, interactively, into repado (see stata-shared): omodel
omodel logit health age grade
// If violated, consider mlogit or gologit2
```

## Multinomial Outcome Models

The following example assumes categories 1, 2 and 3 in that order.
The base category anchors all reported relative risk ratios.

```stata
mlogit occ_cat age grade i.race, baseoutcome(1)
mlogit occ_cat age grade i.race, rrr base(1)  // Relative risk ratios

// Predicted probabilities
predict prob_prof prob_tech prob_service, pr
```

The independence of irrelevant alternatives assumption says that removing
one option leaves the relative odds of the other two unchanged. Compare
the reduced choice set with the full one, keeping a common base. Treat
a negative statistic or a warning about the covariance difference as
inconclusive.

```stata
mlogit occ_cat age grade, baseoutcome(1)
estimates store full
mlogit occ_cat age grade if inlist(occ_cat,1,3), baseoutcome(1)
hausman . full, alleqs constant
```

## Count Data Models

### Poisson Regression

Under a Poisson distribution the conditional mean and variance coincide.
With different observation periods, a positive exposure scales the expected
count. A lack of fit could reflect an incorrect mean or dispersion.

```stata
poisson doctor_visits age grade i.married, irr

// Exposure variable (when observation periods differ)
poisson num_events age education, exposure(months_observed)

estat gof
```

### Negative Binomial Regression

Use the test of zero dispersion printed by `nbreg` for this likelihood fit. Zero is on the boundary. An ordinary likelihood ratio test across commands is inappropriate.

```stata
nbreg doctor_visits age grade i.married, irr
```

### Zero-Inflated Models

When a separate process can force a zero, see `help zip` and `help zinb`.
Explain why such a process is plausible before modeling it.

## Post-Estimation and Interpretation

### The margins Command

Use factor notation for discrete changes and derivatives for continuous
variables. Here health has categories 1 through 4.

```stata
// Average marginal effects (AME)
logit union age grade i.south
margins, dydx(*)                      // average over observed covariates

// At specific values
margins, dydx(*) at(age=30 grade=12)
margins, dydx(*) at(age=(20 30 40 50))

// For factor variables
logit union age grade i.south i.race
margins, dydx(race)

// After ordered logit: predicted probabilities per outcome
ologit health age grade
margins, predict(outcome(1))
margins, predict(outcome(4))
margins, at(age=(30 40 50 60)) predict(outcome(4))
marginsplot

// After count models
poisson doctor_visits age grade i.married, irr
margins, dydx(*)
margins, at(age=(30 40 50 60) married=(0 1))
```

### Predicted Probabilities

```stata
// Binary
logit union age grade south
predict pr_union, pr
generate predicted = (pr_union > 0.5) if !missing(pr_union)
tabulate union predicted              // Confusion matrix

// Ordered
ologit health age grade
predict pr1 pr2 pr3 pr4, pr

// Multinomial
mlogit occ_cat age grade
predict pr_prof pr_tech pr_service, pr

// Count: probability of specific counts
poisson doctor_visits age grade
predict lambda, n                     // Expected count
predict pr0, pr(0)                    // Pr(Y=0)
predict pr_ge3, pr(3,.)              // Pr(Y>=3)
```

## Model Diagnostics and Testing

The grouped test checks calibration. The ROC curve summarizes discrimination. Both describe the estimation data here. Assess prediction on separate data before using the model for new cases.

```stata
logit union age grade south i.race i.married
estimates store full
generate byte used = e(sample)
estat gof, group(10)
estat classification
lroc
predict double standardized if used, rstandard
predict double dev if used, deviance
count if abs(standardized) > 3 & !missing(standardized)
logit union age grade if used
estimates store restricted
lrtest restricted full
estimates stats restricted full
```

## Quick Reference

`margins, post` replaces the active estimation results. Store a fit before
posting margins and restore it before further predictions. Use `predict(xb)`
for a linear index, and choose the desired probability, count or censored
mean explicitly for effects on the outcome scale.
