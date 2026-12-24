# Difference in differences with staggered adoption

Run the examples in order using pinned packages. The data have two cohorts
(groups starting in the same year) and a comparison group that never starts.
The effect is one in every treated period. This makes estimates easy to check
even though the commands can average over different people and periods.

## Treatment dates

Start with an observed treatment indicator. Check the panel key and rule out
reversals. A unit already treated in its first observed period lacks a baseline.
For real panels, check missing periods and earlier treatment history too.

```stata
version 19
clear
set seed 30592
set obs 120
generate long unit_id = _n
generate double level = rnormal()
expand 12
bysort unit_id: generate year = _n
isid unit_id year
xtset unit_id year
generate byte treated = (unit_id <= 40 & year >= 6) | (inrange(unit_id,41,80) & year >= 8)
generate double x = rnormal()
generate double outcome = level + .25*year + treated + .1*x + rnormal(0,.2)
assert inlist(treated,0,1)
by unit_id (year): assert treated[1] == 0
by unit_id (year): assert treated >= treated[_n-1] if _n > 1
by unit_id: egen first_treatment = min(cond(treated == 1, year, .))
generate gvar = cond(missing(first_treatment), 0, first_treatment)
tabulate gvar year
```

`csdid` uses zero for units that never start. `did_imputation` needs their
date left missing. Passing a zero to the latter would imply treatment from
period zero. Keep both variables.

## Two-way fixed effects and the comparison groups

A single regression can use early starters as controls for late starters.
Inspect how much each comparison contributes. The weights on pairs of groups
in this decomposition differ from the implicit weights on cohort effects.
A changing effect in the early group can distort a later comparison.

```stata
xtreg outcome treated i.year, fe vce(cluster unit_id)
local twfe = _b[treated]
bacondecomp outcome treated, ddetail
display "Two-way fixed effects " `twfe'
```

## Group and time effects with csdid

`csdid` 2.0 estimates an effect for each cohort and date. `notyet` includes
units that have yet to start as well as never-treated units. `nevertreated`
limits comparisons to the latter. Set `rseed()` to repeat the bootstrap draws.
Check `e(wald_pvalue)` before another fit replaces it.

```stata
csdid outcome x, ivar(unit_id) time(year) gvar(gvar) method(dr) notyet rseed(20261204)
display "Joint pre-treatment test " e(wald_pvalue)
estat simple
matrix summary = r(table)
local overall = summary[1,1]
estat group
estat calendar
estat event, window(-4 4) post
estimates store cs_event
csdid_plot
```

The simple summary averages post-treatment effects. The other summaries group
them by cohort, calendar date or distance from treatment. At longer horizons
only the earliest starters may still be observed.

```stata
csdid outcome x, ivar(unit_id) time(year) gvar(gvar) method(dr) nevertreated rseed(20261204)
estat simple
matrix comparison = r(table)
display "Including later starters " `overall' "  Never treated only " comparison[1,1]
```

## Imputation

`did_imputation` fits the untreated outcome model using untreated observations.
Its predictions give comparisons for treated observations. Check that each
requested horizon has enough observations and untreated comparisons.

```stata
did_imputation outcome unit_id year first_treatment, cluster(unit_id)
display "Average across treated observations " _b[tau]
did_imputation outcome unit_id year first_treatment, horizons(0/4) pretrend(4) cluster(unit_id)
test pre1 pre2 pre3 pre4
event_plot, stub_lag(tau#) stub_lead(pre#) together default_look
```

For separate cohort estimates pass one weight variable per group. Each selects
which treated observations contribute to that estimate.

```stata
generate byte early = first_treatment == 6
generate byte late = first_treatment == 8
did_imputation outcome unit_id year first_treatment, wtr(early late) cluster(unit_id)
```

## Dynamic effects with did_multiplegt_dyn

Pass treatment status in each period. The first effect covers the first treated
period. The placebo estimates use changes before treatment. `_no_updates`
keeps this package from trying to update itself during the run.

```stata
did_multiplegt_dyn outcome unit_id year treated, effects(5) placebo(3) ///
    cluster(unit_id) _no_updates
display "At adoption " e(Effect_1) "  Joint placebo test " e(p_jointplacebo)
forvalues k = 1/5 {
    display "Periods since adoption " `k'-1 "  Effect " e(Effect_`k')
}
```

## Stata's panel estimator

Use `xthdidregress` for this panel. Here `group()` identifies the districts
that adopt the policy. Ask for the comparison group explicitly. Inspect the
cohort and time summaries before comparing the overall estimate to another fit.

```stata
xtset unit_id year
xthdidregress aipw (outcome x) (treated x), group(unit_id) controlgroup(never)
estat aggregation
estat aggregation, dynamic
estat aggregation, cohort
estat aggregation, time
estat atetplot
```

The commands above do not measure change before treatment against the same
period. `xthdidregress` compares with the previous year and `did_imputation`
with the periods before the listed leads. `csdid` and `did_multiplegt_dyn`
use the year before adoption. Do not compare the early estimates across commands.

When each year holds different people, use `hdidregress` with `time()`.
The panel command follows the same units over time. It does not stop when
rows are missing: a unit with no row in its adoption year moves to a later
cohort. Check for gaps first.

## Stacked event studies

Build one comparison per cohort. Reuse never-treated districts in each
comparison. Give each stack its own unit and year effects. Keep all indicators
zero for comparison districts. Restrict each stack to the same window so that
the only omitted treated period is the year before adoption.

```stata
preserve
tempfile original stacked
save `original'
levelsof gvar if gvar > 0 & !missing(gvar), local(cohorts)
local first = 1
foreach cohort of local cohorts {
    use `original', clear
    keep if inlist(gvar,0,`cohort') & inrange(year-`cohort',-4,4)
    generate stack = `cohort'
    generate relative = year-stack if gvar == stack
    if !`first' append using `stacked'
    save `stacked', replace
    local first = 0
}
egen long stack_id = group(stack unit_id)
isid stack_id year
forvalues k = 4(-1)2 {
    generate byte lead`k' = relative == -`k'
}
forvalues k = 0/4 {
    generate byte lag`k' = relative == `k'
}
reghdfe outcome lead4-lead2 lag0-lag4, absorb(stack_id stack#year) vce(cluster unit_id)
assert _se[lag0] > 0 & !missing(_se[lag0])
test lead4 lead3 lead2
display "First treated period " _b[lag0]
restore
```

Cluster on the original district because copies in different stacks share
the same observations. The pooled coefficient need not give equal weight to
each cohort. For cohort-specific estimates and plots, see
[event studies](event-study.md). For one common date, see
[difference in differences](../references/difference-in-differences.md).
