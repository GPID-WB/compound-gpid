# Sample Selection Models in Stata

## Overview

Distinguish two questions. When outcomes are observed only for respondents,
model who responds and how that relates to the outcome. When outcomes are
observed in both treatment groups but treatment is endogenous, model treatment
assignment instead.

## The Heckman Selection Model

`heckman` models selection with a probit and a continuous outcome with a
linear equation. The standard model assumes jointly normal errors.
`rho` is their correlation and `sigma` is the outcome error's standard
deviation. A positive rho means that, at the same covariates, selected
people have a higher expected outcome than the population mean at those
covariates. For a binary outcome see `help heckprobit`.

## Heckman Two-Step Estimator

Use one row per person, including nonrespondents. Here employment is
observed for everyone and wages only for workers. The examples assume
complete covariates and use children as a hypothetical exclusion. Assess
that assumption for the study before fitting the model.

```stata
assert inlist(employed, 0, 1) & missing(wage) == (employed == 0)
heckman wage grade experience, ///
    select(employed = grade experience children) twostep
test lambda
```

## Maximum Likelihood Estimation

Without `twostep`, Stata maximizes the joint likelihood. For this fit,
`vce(robust)` and `vce(cluster id)` are available. The two-step estimator
has its own variance calculation.

## The Inverse Mills Ratio

For a selected person the inverse Mills ratio is the standard normal
density at the selection index divided by its cumulative probability.
Its coefficient, lambda, equals rho times sigma. A manual second-stage
regression illustrates the point estimates. Its ordinary standard errors
ignore the estimated first stage.

```stata
probit employed grade experience children
predict double z, xb
generate double imr = exp(lnnormalden(z) - lnnormal(z)) if employed == 1

regress wage grade experience imr if employed == 1

* For inference, heckman with twostep accounts for estimating the IMR.
* A failure to reject zero does not rule out selection.
```

## Testing for Selection Bias

These tests concern zero error correlation under the model. A failure to reject does not establish that selection is harmless.

```stata
heckman wage grade experience, ///
    select(employed = grade experience children)

* Reported automatically in output as Wald or LR test of rho=0
* Manual Wald test:
test _b[/athrho] = 0
```

```stata
constraint define 1 [/]athrho = 0
heckman wage grade experience, ///
    select(employed = grade experience children) constraints(1)
estimates store restricted

heckman wage grade experience, ///
    select(employed = grade experience children)
estimates store unrestricted

lrtest unrestricted restricted
```

## Exclusion Restrictions

An excluded variable must help explain selection. It also needs a credible
reason to have no direct effect on the outcome and to be unrelated to the
outcome error, given the controls. For instance, children might affect
hours or job choice as well as employment. Having an exclusion alone
does not resolve these concerns.

A test in the selection equation addresses relevance only. Dropping a
variable from that equation and comparing likelihoods also tests its
contribution to selection. Neither test establishes the exclusion.

```stata
probit employed grade experience children
test children
```

## Interpretation and Marginal Effects

The outcome slope describes the population outcome equation under the model.
The expected outcome among workers includes an additional selection term.
Use `if` to average that slope over workers. Without it, `margins` averages
over the covariates of everyone in the estimation sample.
Use `yexpected` only if assigning zero to unobserved outcomes makes sense.

```stata
heckman wage grade experience, select(employed = grade experience children)
margins, dydx(grade) predict(xb)         // population outcome
margins, dydx(grade) predict(psel)       // selection probability
margins if employed == 1, dydx(grade) predict(ycond)  // among workers
margins, dydx(grade) predict(yexpected)  // wage set to zero for nonworkers
```

```stata
predict double wage_mean, xb
predict double index, xbsel
predict double psel, psel
predict double ycond, ycond
predict double yexpected, yexpected
predict double fitted_imr, mills
assert reldif(yexpected, psel*ycond) < 1e-7 if e(sample)
```

```stata
* Stata parameterizes rho as athrho (inverse hyperbolic tangent)
nlcom (rho: tanh(_b[/athrho]))
```

## Treatment Effect Models

Use `etregress` when treatment and outcome errors can be correlated.
Here training and wages are observed for both groups. Distance is assumed
to affect participation only through the assignment equation.

```stata
etregress wage education age, treat(training = education age distance)
predict double effect if e(sample), cte
summarize effect
```

## Complete Examples

### Example 1: Test Scores Observed Only for Respondents

```stata
version 19
clear
set seed 283
set obs 1500
generate double skill = rnormal()
generate double distance = runiform()
generate double shock = rnormal()
generate byte responded = 0.5 + 0.4*skill - distance + shock > 0
generate double score = 12 + 2*skill + 0.6*shock + rnormal() if responded

* Distance affects response only. The shared shock also affects scores.
regress score skill if responded
estimates store observed
heckman score skill, select(responded = skill distance) twostep nolog
estimates store two_step
test lambda
heckman score skill, select(responded = skill distance) nolog
estimates store full_ml

* Compare the estimated slopes with the known slope of 2.
estimates table observed two_step full_ml, equations(1) keep(skill) b(%9.4f) se
test _b[/athrho] = 0
margins if responded == 1, dydx(skill) predict(ycond)  // among respondents
margins, dydx(skill) predict(psel)       // response probability
margins, dydx(skill) predict(yexpected)  // score with nonresponses set to zero
```

### Example 2: Treatment Effects (Job Training)

Here education modifies the treatment effect. The interaction model has a common outcome error across treatment states. Each average uses the indicated group in the estimation sample. The usual `margins` standard errors treat the observed covariate values as fixed.

```stata
* etregress with exclusion restrictions
etregress wage c.education##i.training age urban, ///
    treat(training = education age urban distance eligible)
estimates store te_mle

* Test for endogenous treatment
test _b[/athrho] = 0

* Treatment effects
margins, predict(cte)                         // all participants and nonparticipants
margins if training==1, predict(cte)          // participants
margins if training==0, predict(cte)          // nonparticipants

* Heterogeneity
margins, at(education=(8(2)20)) predict(cte)
marginsplot, title("Training Effect by Education Level")

predict double training_effect if e(sample), cte
summarize training_effect
```

## Quick Reference

Report the selection rule, observations in each group, exclusion argument,
fitting method and uncertainty. State whose expected outcome is being
reported and how missing outcomes enter it. For counts observed only after
selection, see `help heckpoisson` for a model designed for that case.
