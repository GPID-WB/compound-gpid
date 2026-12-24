# Propensity score matching with psmatch2

Use a pinned copy of `psmatch2` and its companion `pstest`. Run the blocks in order.
The program adds two units to earnings. The probability of joining rises with income.
See [matching methods](../references/matching-methods.md) for the assumptions and
the distinction between overlap and balance.

## Basic workflow

```stata
version 19
clear
which psmatch2
which pstest
set seed 30592
set obs 1500
generate long id = _n
isid id
generate double income = rnormal()
generate double age = 35 + 7*rnormal()
generate byte treatment = runiform() < invlogit(-.3 + income + .05*(age-35))
generate double earnings = 18 + 2*treatment + income + rnormal()
generate double hours = 30 + treatment + income + rnormal()
logit treatment age income
predict double pscore if e(sample), pr
psmatch2 treatment, outcome(earnings) pscore(pscore) neighbor(1) common ties
local att = r(att)
return list
```

## Variables created by psmatch2

`_pscore` is the person's own score. With `common`, treated people outside
the control range lose support. Some controls inside that range are never used.
A positive, nonmissing `_weight` marks a contribution to this match.
Controls can be used more than once. With `ties`, equally close controls can
share a weight. Keep the original identifier, since the command can reorder the data.

```stata
assert abs(_pscore-pscore) < 1e-6
tabulate treatment _support, row
count if treatment == 0 & _support == 1 & missing(_weight)
tabulate _weight if treatment == 0
summarize _pdif if treatment == 1 & _support == 1, detail
pstest age income, both graph
psgraph
```

## Saving matched samples

The following check reconstructs the average effect on participants (ATT)
from the two weighted means. Save a copy before trying another method.
The next call to `psmatch2` replaces the match variables.

```stata
preserve
keep if _support == 1 & _weight > 0 & !missing(_weight)
isid id
forvalues g = 0/1 {
    quietly summarize earnings if treatment == `g' [aw=_weight], meanonly
    local y`g' = r(mean)
}
assert abs(`att' - (`y1' - `y0')) < 1e-6
tempfile matched
save `matched'
restore
```

## ATT, ATE, ATU

For the full sample use `ate` without trimming here. It also estimates the effect
on nonparticipants (ATU). Reversing the treatment indicator would reverse the
direction of their contrast. Check the overall effect (ATE) using the treated share.

```stata
psmatch2 treatment, outcome(earnings) pscore(pscore) neighbor(1) ate ties
local att = r(att)
local atu = r(atu)
local ate = r(ate)
quietly summarize treatment, meanonly
local share = r(mean)
assert abs(`ate' - (`share'*`att' + (1-`share')*`atu')) < 1e-6
display "Participants " `att' "  Nonparticipants " `atu' "  All " `ate'
```

## Multiple outcomes

Use named results for each outcome. The unsuffixed `r(att)` holds the last one.
Missing outcomes can change the sample, so check all of them together.

```stata
assert !missing(earnings, hours, treatment, pscore)
psmatch2 treatment, outcome(earnings hours) pscore(pscore) neighbor(1) common ties
local earnings_effect = r(att_earnings)
local hours_effect = r(att_hours)
assert !missing(`earnings_effect', `hours_effect')
display "Earnings " `earnings_effect' "  Hours " `hours_effect'
```

## Matching algorithms

Compare the number of neighbours, a radius around each score and a smooth
weighting function. Review balance after each choice. A different set of
matched participants can explain a change in the estimate.

```stata
foreach method in "neighbor(1) ties" "neighbor(3) ties" "radius caliper(.05)" ///
    "kernel kerneltype(epan) bwidth(.06)" "llr kerneltype(epan) bwidth(.06)" {
    quietly psmatch2 treatment, outcome(earnings) pscore(pscore) `method' common
    local effect = r(att)
    quietly count if treatment == 1 & _support == 1 & !missing(_weight)
    display "`method'  ATT " `effect' "  Participants " r(N)
    pstest age income, both
}
```

## Standard errors

The package's standard error ignores that the score is estimated, whether you
supply it or the command fits it. For nearest neighbours with an estimated score,
compare with `teffects psmatch`, which fits the score and accounts for that step.
Use the same sample and target. The ordinary bootstrap can fail for matching
with a fixed number of neighbours.

```stata
psmatch2 treatment, outcome(earnings) pscore(pscore) neighbor(1) ties
local external = r(att)
teffects psmatch (earnings) (treatment age income), atet nn(1)
display "Difference across commands " _b[ATET:r1vs0.treatment] - `external'
tebalance summarize
```

## Differences in changes after matching

Build a two-period panel from the same people. Treatment starts in period 1.
Match once using baseline information. Carry the weight to both periods for
each matched person. The comparison requires parallel changes without treatment
after matching. Clustering by person allows dependence across their two records.
The regression takes the match as given.

```stata
set seed 417
sort id
generate double baseline = 18 + income + rnormal()
expand 2
bysort id: generate byte post = _n - 1
isid id post
generate double outcome = cond(post, earnings+1, baseline)
preserve
keep if post == 0
psmatch2 treatment, pscore(pscore) neighbor(1) common ties
keep if _support == 1 & _weight > 0 & !missing(_weight)
keep id _weight
rename _weight match_weight
isid id
tempfile weights
save `weights'
restore
merge m:1 id using `weights', assert(master match) keep(match) nogenerate
bysort id (post): assert _N == 2 & match_weight[1] == match_weight[2]
regress outcome i.treatment##i.post [aw=match_weight], vce(cluster id)
local did = _b[1.treatment#1.post]
bysort id (post): generate double change = outcome[2]-outcome[1] if post == 1
regress change treatment [aw=match_weight] if post == 1
assert abs(_b[treatment]-`did') < 1e-6
```
