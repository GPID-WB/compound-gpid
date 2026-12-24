# Matching Methods in Stata

Matching compares people with similar characteristics measured before treatment.
For a causal reading, assume that these characteristics account for selection into treatment,
that a suitable comparison exists and that one person's treatment does not change another's outcome.
A good match on observed characteristics cannot rule out hidden differences.

Run the blocks in order. The simulated program adds two units to everyone's earnings.
People with higher prior income are more likely to enter. The raw difference mixes the
program's effect with this difference in income.

## Propensity scores and common support

A propensity score is the probability of treatment given the selected characteristics.
Choose them using the design of the study. Avoid outcomes of the intervention.

```stata
version 19
clear
set seed 30592
set obs 1800
generate long id = _n
isid id
generate double age = 35 + 7*rnormal()
generate double income = rnormal()
generate byte treatment = runiform() < invlogit(-.3 + income + .05*(age-35))
generate double earnings = 18 + 2*treatment + income + rnormal()
tabstat earnings age income, by(treatment)
logit treatment age income
predict double pscore if e(sample), pr
histogram pscore, by(treatment)
```

Intersect the two observed score ranges. A point inside that intersection can still have
no close neighbour. Count the losses in each group before deciding whether to restrict the
sample. With trimming, the target population changes.

```stata
forvalues g = 0/1 {
    quietly summarize pscore if treatment == `g', meanonly
    assert r(N) > 0
    local lo`g' = r(min)
    local hi`g' = r(max)
}
local lower = max(`lo0', `lo1')
local upper = min(`hi0', `hi1')
assert `lower' <= `upper'
generate byte common_support = inrange(pscore, `lower', `upper')
tabulate treatment common_support, row
```

## Nearest neighbours

The average effect on those treated (ATT, also called ATET) uses the treated group
as its target. The average treatment effect (ATE) uses both groups.
Here the same effect applies to everyone. In practice decide which group matters before fitting.

```stata
teffects psmatch (earnings) (treatment age income), atet generate(nn)
predict double po0 po1, po
predict double ps, ps tlevel(1)
assert abs(ps-pscore) < 1e-6 if e(sample)
local att = _b[ATET:r1vs0.treatment]
generate double contrast = po1 - po0
quietly summarize contrast if treatment == 1, meanonly
assert abs(r(mean)-`att') < 1e-6
display "Matched effect on participants " `att'
```

`generate(nn)` records neighbour row numbers for prediction. Predict before sorting.
The two potential outcomes are estimates. A difference between them for one person
does not reveal that person's true treatment effect.

## Balance and sensitivity

Inspect the adjusted differences in means, the ratios of variances and the shapes
of the distributions. A similar mean can hide different tails.

```stata
tebalance summarize
tebalance density income
tebalance box age
teffects overlap, ptlevel(1)
```

A caliper sets the maximum distance between scores. Specify the distances in score
units. If Stata cannot find the requested matches, inspect the observations that
lack comparisons before changing the design. These example distances are for the simulation.

```stata
foreach c in .15 .25 {
    quietly teffects psmatch (earnings) (treatment age income), atet nn(1) caliper(`c')
    display "Caliper " `c' "  ATT " _b[ATET:r1vs0.treatment]
}
forvalues k = 1/3 {
    quietly teffects psmatch (earnings) (treatment age income), atet nn(`k')
    estimates store nn`k'
}
estimates table nn1 nn2 nn3, stats(N) b se
```

## Matching on characteristics

`nnmatch` compares the characteristics directly. The Mahalanobis distance scales
them using their covariance. Here `biasadj` adjusts for remaining differences
in age and income using a linear model.

```stata
teffects nnmatch (earnings age income) (treatment), atet ///
    metric(maha) biasadj(age income)
tebalance summarize
```

## Compare estimates for the same people

Keep the target, covariates and sample fixed. Inspect differences between matching,
outcome regression, inverse probability weighting and a combination of the last two.
Agreement cannot establish that the selection assumptions hold.

```stata
teffects ra (earnings age income) (treatment), atet
estimates store regression
teffects ipw (earnings) (treatment age income), atet
estimates store ipw
teffects ipwra (earnings age income) (treatment age income), atet
estimates store dr
estimates table nn1 regression ipw dr, stats(N) b(%9.2f) se(%9.2f)
```

With survey data, `teffects psmatch` and `teffects nnmatch` refuse sampling weights.
`teffects ipw`, `ipwra` and `aipw` accept `[pweight=]`.

See [treatment effects](treatment-effects.md) for the models and
[psmatch2](../packages/psmatch2.md) for radius matching and smooth weights, matched samples
and differences in changes over time. Those examples require a pinned copy of `psmatch2`.

## Bandwidth sensitivity

Here each treated person receives a weighted comparison from nearby controls.
The bandwidth sets the width of that neighbourhood. Record the number of treated
people retained as well as the estimate at each width.

```stata
which psmatch2
foreach bw of numlist 0.02 0.04 0.06 0.08 0.10 {
    quietly psmatch2 treatment, outcome(earnings) pscore(pscore) ///
        kernel kerneltype(epan) bwidth(`bw') common
    local effect = r(att)
    quietly count if treatment == 1 & _support == 1 & !missing(_weight)
    display "Bandwidth " `bw' "  ATT " `effect' "  Participants " r(N)
}
```

## Balance after matching

A model that can still predict participation from the adjusted sample suggests
remaining differences. Use the matching weights in that sample. Checking support
alone includes unused controls and misses the reuse of others. Inspect each
characteristic too. The overall fit statistic can hide a large individual difference.

```stata
psmatch2 treatment, pscore(pscore) outcome(earnings) neighbor(1) common ties
pstest age income, both graph
quietly logit treatment age income
local before = e(r2_p)
quietly logit treatment age income if _support == 1 [iweight=_weight]
display "Pseudo R squared before " `before' "  after " e(r2_p)
```

## Conditional quantiles

This last calculation describes conditional differences in the matched sample.
Reusing a control changes its weight without creating more independent people.
Use robust uncertainty estimates for the weighted regression. They still treat
the fitted score and match as fixed. These intervals do not cover uncertainty
from the entire matching procedure.

```stata
foreach q of numlist 0.25 0.50 0.75 {
    qreg earnings treatment age income if _support == 1 [pweight=_weight], ///
        quantile(`q') vce(robust)
    estimates store qte_`=round(100*`q')'
}
estimates table qte_25 qte_50 qte_75, stats(N) b(%9.2f) se(%9.2f)
```
