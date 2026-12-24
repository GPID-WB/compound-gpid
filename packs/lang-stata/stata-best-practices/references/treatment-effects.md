# Treatment Effects and Causal Inference

## Choose the population

The average treatment effect (ATE) averages the difference between two potential
outcomes over everyone. The average effect on the treated (ATET or ATT) averages
over participants. The two can differ even when selection is fully explained.

Run the blocks in order. The simulated gain from training is `2 + income`.
People with higher prior income are more likely to train. This makes it possible
to check both estimates against the gains built into the data.

```stata
version 19
clear
set seed 492831
set obs 4000
generate double age = 35 + 6*rnormal()
generate double income = rnormal()
generate byte training = runiform() < invlogit(-.3 + .7*income + .04*(age-35))
generate double gain = 2 + income
generate double wage = 12 + .2*age + income + training*gain + rnormal()
generate byte employed = runiform() < invlogit(income + .5*training)
summarize gain, meanonly
local true_ate = r(mean)
summarize gain if training == 1, meanonly
local true_atet = r(mean)
display "Known ATE " `true_ate' "  Known ATET " `true_atet'
```

For a causal interpretation assume comparable potential outcomes given the
pre-treatment variables, overlap between groups, a well-defined treatment and
no effects on other people. Check the timing of the variables. For example,
earnings measured after training cannot serve as prior income.

## Regression adjustment

`ra` fits an outcome model in each group. Average the difference between the
two predictions over the intended population. Stata takes one statistic per fit.
Use `pomeans` separately to see the mean under each treatment level.

```stata
teffects ra (wage age income) (training), ate coeflegend
estimates store ra
local ate = _b[ATE:r1vs0.training]
predict double wage0 wage1, cmean
generate double predicted_gain = wage1-wage0
quietly summarize predicted_gain, meanonly
assert abs(r(mean)-`ate') < 1e-6
teffects ra (wage age income) (training), pomeans
teffects ra (wage age income) (training), atet
estimates store ra_treated
local atet = _b[ATET:r1vs0.training]
quietly summarize predicted_gain if training == 1, meanonly
assert abs(r(mean)-`atet') < 1e-6
display "Estimated ATE " `ate' "  Estimated ATET " `atet'
```

For a binary outcome, a logit model gives predicted probabilities.
The reported effect is a difference in probabilities. Multiply by 100
to express the change in percentage points.

```stata
teffects ra (employed age income, logit) (training), ate
lincom 100 * _b[ATE:r1vs0.training]
```

## Inverse probability weighting

`ipw` models participation. For the ATE each person receives the reciprocal of
the probability of their observed treatment. `tlevel(1)` requests the fitted
probability of training. Extreme weights can give a few people large influence.

```stata
teffects ipw (wage) (training age income, logit), ate
estimates store ipw
local weighted = _b[ATE:r1vs0.training]
predict double ps if e(sample), ps tlevel(1)
assert ps > 0 & ps < 1 if e(sample)
generate double wt = cond(training, 1/ps, 1/(1-ps)) if e(sample)
summarize wt, detail
forvalues g = 0/1 {
    quietly summarize wage if training == `g' [aw=wt], meanonly
    local mean`g' = r(mean)
}
assert abs(`weighted' - (`mean1'-`mean0')) < 1e-6
```

## Balance and overlap

Run these diagnostics after the weighting model. `tebalance` is unavailable
after `teffects ra`. Look at the adjusted mean differences and variance ratios
and compare the distributions. Neither large p-values nor similar means
establish that the remaining differences are harmless.

```stata
tebalance summarize
tebalance density income
teffects overlap, ptlevel(1)
tabstat ps, by(training) statistics(min p10 p50 p90 max)
```

For a study, specify the balance criteria before looking at outcomes.
Record the largest acceptable absolute standardized difference as `<std_diff_threshold>`
and the acceptable variance ratio range as `<lower_variance_ratio>` to `<upper_variance_ratio>`.
Explain the choice. A ratio near one means similar spreads and can coexist with different means.

A restriction to a narrower score range changes the target. State the rule
and the number excluded in each group. Refitting after restriction can change
the scores again. Keep the original scores for the sample definition.

```stata
generate byte inside = inrange(ps,.1,.9)
tabulate training inside, row
teffects ipw (wage) (training age income) if inside, ate
```

## Doubly robust estimation

Augmented inverse probability weighting (`aipw`) adds a weighted correction
to predictions. `ipwra` fits weighted outcome models. Under the identification
assumptions and usual regularity conditions, a correct outcome model or a
correct treatment model can suffice for consistency. Both can be wrong.

```stata
teffects aipw (wage age income) (training age income), ate
estimates store aipw
teffects ipwra (wage age income) (training age income), ate
estimates store ipwra
teffects psmatch (wage) (training age income), ate nn(3)
estimates store psm
estimates table ra ipw aipw ipwra psm, stats(N) b(%7.3f) se(%7.3f)
```

## Matching

The score model uses pre-treatment characteristics. `generate(nn)` saves row
numbers of neighbours so prediction can run. Keep the row order until prediction
finishes. See [matching methods](matching-methods.md) for direct matching on
characteristics, maximum distances and checks on the comparisons.

```stata
teffects psmatch (wage) (training age income), atet generate(nn)
predict double match_score, ps tlevel(1)
tebalance box age
tebalance summarize
teffects ipw (wage) (training age income), atet
estimates store ipw_treated
teffects ipwra (wage age income) (training age income), atet
estimates store dr_treated
estimates table ra_treated ipw_treated dr_treated, stats(N) b se
```

## Reporting a relative effect

For this ATE, the denominator is the modeled mean wage if nobody trained.
It differs from the observed mean among nonparticipants. Use `nlcom` so
both estimated quantities enter the uncertainty calculation. A ratio can
be unstable if the denominator is near zero.

```stata
estimates restore ra
test _b[ATE:r1vs0.training] = 0
nlcom (percent: 100 * _b[ATE:r1vs0.training] / _b[POmean:0.training])
```

Report the population, the covariates and their timing, the overlap diagnostics,
the effect in natural units and the uncertainty interval. Investigate disagreement
between methods before attributing it to treatment heterogeneity.
