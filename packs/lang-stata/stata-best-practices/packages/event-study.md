# Event studies in Stata

An event study compares changes at different distances from treatment.
A lead refers to an earlier period. Lag zero is the first treated period.
Use the last untreated period as the reference here. See
[choosing the reference period](../references/difference-in-differences.md#choosing-the-reference-period)
for early responses and the need for a comparison group.

Run each section from its data setup. Pin `eventdd`, `hdfe`, `reghdfe`, `ftools`,
`eventstudyinteract`, `avar`, `event_plot` and `csdid` with their dependencies.

## One date with eventdd

Half the districts start in year 6. The other half have no event date.
Leave their relative time missing. A large negative number could put them
into the earliest bin. The simulated change is one unit from adoption.

```stata
version 19
clear
set seed 1974
set obs 100
generate long unit_id = _n
generate double level = rnormal()
expand 12
bysort unit_id: generate year = _n
isid unit_id year
generate byte treated = unit_id <= 50
generate rel_time = year - 6 if treated
generate double outcome = level + .3*year + treated*(year >= 6) + .2*rnormal()
which hdfe
eventdd outcome, timevar(rel_time) baseline(-1) leads(4) lags(5) accum ///
    method(hdfe, absorb(unit_id year) cluster(unit_id)) ci(rcap) ///
    graph_op(xtitle("Years from adoption") ytitle("Change relative to year -1"))
matrix list e(b)
display "First treated year " _b[lag0]
local adoption = _b[lag0]
test lead4 lead3 lead2
```

`accum` pools the tails. The first plotted lead includes year −4 and earlier,
and the last lag includes year 5 and later. The joint test checks whether
the included pre-treatment contrasts are zero. Low power can hide deviations.

## Check the comparison with explicit indicators

Build the indicators explicitly. Never-treated districts must have zeros in
every column. Missing numbers sort above finite numbers in Stata, so the
upper tail needs a guard. Keep period −1 out of the regression.

```stata
generate byte before4 = rel_time <= -4
generate byte before3 = rel_time == -3
generate byte before2 = rel_time == -2
forvalues k = 0/4 {
    generate byte after`k' = rel_time == `k'
}
generate byte after5 = rel_time >= 5 & !missing(rel_time)
reghdfe outcome before4-before2 after0-after5, absorb(unit_id year) vce(cluster unit_id)
assert abs(_b[after0]-`adoption') < 1e-6
estimates store common_date
event_plot common_date, stub_lead(before#) stub_lag(after#) together ///
    plottype(scatter) ciplottype(rcap) ///
    graph_opt(xtitle("Years from adoption") ytitle("Change relative to year -1") ///
    note("Endpoints include all earlier or later periods."))
```

The equality checks the estimate at adoption. A display window alone does
not pool observations. State which periods each endpoint represents.

## Staggered adoption with eventstudyinteract

Start a new example. The early group gains one unit, the late group gains
three and the comparison group never starts. At adoption both cohorts
contribute equally, so the target is two. At longer horizons only the early
group remains. A change in the plotted average can reflect this change in
composition even if each cohort's effect stays constant.

```stata
version 19
clear
set seed 38711
set obs 150
generate long unit_id = _n
generate first_treat = cond(unit_id <= 50, 5, cond(unit_id <= 100, 7, .))
generate byte never_treated = missing(first_treat)
generate double level = rnormal()
expand 11
bysort unit_id: generate year = _n
isid unit_id year
generate rel_time = year-first_treat
generate double outcome = level + year/4 + .2*rnormal()
replace outcome = outcome + 1 if first_treat == 5 & year >= 5
replace outcome = outcome + 3 if first_treat == 7 & year >= 7
tabulate rel_time first_treat if !never_treated
```

The observed times run from −6 through 6. Give the command one indicator
per relative period except −1. It forms the cohort interactions internally.
Pass the estimates and their covariance from `e(b_iw)` and `e(V_iw)`
to the plot. The usual `e(b)` contains the underlying regression.

```stata
forvalues k = 6(-1)2 {
    generate byte lead`k' = rel_time == -`k'
}
forvalues k = 0/6 {
    generate byte lag`k' = rel_time == `k'
}
eventstudyinteract outcome lead6-lead2 lag0-lag6, ///
    cohort(first_treat) control_cohort(never_treated) ///
    absorb(unit_id year) vce(cluster unit_id)
matrix effects = e(b_iw)
matrix uncertainty = e(V_iw)
matrix list effects
local first = effects[1,colnumb(effects,"lag0")]
event_plot effects#uncertainty, stub_lag(lag#) stub_lead(lead#) together ///
    default_look graph_opt(xtitle("Years from adoption") ytitle("Effect"))
```

Check the first point directly. Subtract the comparison group's change
over the same two years from each cohort's change. The equal cohort sizes
justify equal weights here.

```stata
bysort unit_id (year): generate double delta = outcome-outcome[_n-1]
foreach g in 5 7 {
    quietly summarize delta if year == `g' & first_treat == `g', meanonly
    local change = r(mean)
    quietly summarize delta if year == `g' & never_treated, meanonly
    local effect`g' = `change'-r(mean)
}
display "At adoption " `first' "  By cohort " `effect5' " and " `effect7'
assert abs(`first'-(`effect5'+`effect7')/2) < 1e-5
```

## Compare with csdid

Use zero for the comparison group's date in `csdid` 2.0. Use the same
never-treated comparison group for this check. Inspect the posted coefficient
names before plotting. Here `Tp0` is the first treated period.

```stata
generate gvar = cond(never_treated, 0, first_treat)
csdid outcome, ivar(unit_id) time(year) gvar(gvar) method(dr) nevertreated rseed(20261204)
display "Pre-treatment test " e(wald_pvalue)
estat event, window(-6 6) post
estimates store cs_event
matrix list e(b)
assert abs(_b[Tp0]-`first') < 1e-5
event_plot cs_event, default_look stub_lag(Tp#) stub_lead(Tm#) together
```

Report the reference period, which cohorts contribute to each point, the
comparison group and the clustering level. For imputation and stacked
comparisons see [staggered adoption](did.md).
