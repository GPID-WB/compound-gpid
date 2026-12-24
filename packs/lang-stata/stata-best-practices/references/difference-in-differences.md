# Difference in differences

The comparison asks how much more the outcome changed in the treated group.
For a causal reading, the groups must have had parallel changes without treatment.
Check for early responses, spillovers to controls, other policies and changes
in the people observed. Similar trends before treatment cannot prove the assumption.

## One common start date

Run these blocks in order. Assign the program at random to 40 of 80 districts.
Everyone experiences a common time trend. The program adds one unit from year 6.

```stata
version 19
clear
set seed 2794
set obs 80
generate long unit_id = _n
isid unit_id
generate double draw = runiform()
sort draw unit_id
generate byte treated = _n <= 40
generate double level = rnormal()
expand 10
bysort unit_id: generate year = _n
isid unit_id year
xtset unit_id year
generate byte post = year >= 6
generate byte post_treatment = treated * post
generate double outcome = level + .5*year + post_treatment + rnormal(0,.2)
```

## Compare the four means

Calculate the before and after changes separately. The comparison uses equal
numbers of observations per unit and period in this balanced panel.

```stata
forvalues g = 0/1 {
    forvalues t = 0/1 {
        quietly summarize outcome if treated == `g' & post == `t', meanonly
        local y`g'`t' = r(mean)
    }
}
local did = (`y11'-`y10') - (`y01'-`y00')
display "Difference in changes " `did'
regress outcome i.treated##i.post, vce(cluster unit_id)
assert abs(_b[1.treated#1.post]-`did') < 1e-6
```

## Two-way fixed effects

Unit effects account for fixed differences across districts. Year effects absorb
common shocks. Omitting the year indicators from `xtreg` would attribute the
common upward trend to the program. Cluster by district because assignment
is at that level and observations on the same district may be dependent.

```stata
xtreg outcome post_treatment i.year, fe vce(cluster unit_id)
assert abs(_b[post_treatment]-`did') < 1e-6
```

With a pinned copy of `reghdfe`, absorb both sets of indicators and compare
the coefficient. The equality with the four means here relies on the balanced
design and common start date.

```stata
reghdfe outcome post_treatment, absorb(unit_id year) vce(cluster unit_id)
assert abs(_b[post_treatment]-`did') < 1e-6
```

## Testing and visualizing parallel trends

Plot both groups in calendar time. To check for different linear trends before
treatment, restrict the test to those years. Also check the pattern year by year.

```stata
preserve
collapse (mean) outcome, by(treated year)
twoway (connected outcome year if treated == 0, sort) ///
       (connected outcome year if treated == 1, sort), ///
       xline(5.5) legend(order(1 "Comparison" 2 "Program"))
restore
xtreg outcome i.year 1.treated#c.year if year < 6, fe vce(cluster unit_id)
test 1.treated#c.year
```

### Choosing the Reference Period

Year 5 is the last year before treatment. Use an earlier baseline if people
can change their behaviour in advance, and model those early responses.
The omitted period determines the meaning of every contrast. Include the
other observed periods or explicitly group them into endpoints.

```stata
xtreg outcome ib5.year##i.treated, fe vce(cluster unit_id)
test 1.year#1.treated 2.year#1.treated 3.year#1.treated 4.year#1.treated
lincom 6.year#1.treated
```

The test asks whether the four earlier differences relative to year 5 are
jointly zero. The last line estimates the first year's effect relative to year 5.
With everyone starting at the same time and no comparison group, the year
effects alone could explain the entire change.

### A placebo date

Pretend treatment started in year 4. Retain the comparison districts and
stop before the real start. A large contrast calls for investigation.

```stata
generate byte placebo = treated * (year >= 4)
xtreg outcome placebo i.year if year < 6, fe vce(cluster unit_id)
```

## Randomization inference

Test the sharp null of no effect on any district in any year. Reproduce the
original assignment rule. For this balanced design with one start date, each
district can be represented by its change. Shuffling the labels on those
80 changes assigns entire treatment paths and keeps exactly 40 treated.
Shuffling each year separately would allow treatment to switch on and off.

```stata
set seed 25173
preserve
collapse (mean) outcome, by(unit_id treated post)
reshape wide outcome, i(unit_id treated) j(post)
isid unit_id
generate double change = outcome1-outcome0
assert !missing(change)
quietly regress change treated
assert abs(_b[treated]-`did') < 1e-6
local draws = 999
local extreme = 0
forvalues j = 1/`draws' {
    quietly generate double draw = runiform()
    sort draw unit_id
    quietly generate byte assigned = _n <= 40
    quietly regress change assigned
    assert !missing(_b[assigned])
    local extreme = `extreme' + (abs(_b[assigned]) >= abs(`did')-1e-10)
    drop draw assigned
}
display "Two-sided simulation p-value " (1+`extreme')/(1+`draws')
restore
```

Count ties, allowing for rounding, and include the observed assignment.
This simulation only describes the stated random assignment. A stratified
design would require shuffling within strata.

## Staggered treatment adoption

When start dates vary, a two-way fixed effects regression can compare newly
treated districts with already treated ones. Changing effects can then distort
the result. Decide which cohorts and periods to average. Check that each
comparison has untreated districts left at that date.

- [Staggered adoption](../packages/did.md) shows how to code dates and compare estimates.
- [Event studies](../packages/event-study.md) shows changes relative to treatment and a stacked comparison.
- [Synthetic control](../packages/synth.md) builds a weighted comparison for one treated unit.
