# Modern Difference-in-Differences Packages in Stata

## Introduction

Traditional two-way fixed effects (TWFE) regression can produce biased estimates under staggered treatment adoption with heterogeneous effects. TWFE uses already-treated units as controls for newly-treated units ("forbidden comparisons"), creating negative weights.

**Modern packages solve this by:**
- Using only valid comparisons (never-treated or not-yet-treated as controls)
- Explicitly modeling treatment effect heterogeneity
- Providing transparent aggregation schemes

**Packages covered:**
- **csdid**: Callaway-Sant'Anna group-time ATTs with flexible aggregation
- **did_multiplegt_dyn**: de Chaisemartin-D'Haultfoeuille with built-in placebos and dynamics
- **did_imputation**: Borusyak-Jaravel-Spiess imputation-based estimator (most efficient)
- Stata 18 built-ins **hdidregress** (repeated cross-sections) and **xthdidregress** (panel data): heterogeneous DiD with AIPW, IPW, RA and TWFE; `didregress` (Stata 17) fits the standard DiD only
- **eventstudyinteract**: Sun-Abraham interaction-weighted estimator
- **stackedev**: Stacked event study approach

### Installation

Install these once from SSC, outside the analysis do-files, and pin their versions with `repado` (from `repkit`). Core packages: `csdid`, `drdid`, `did_multiplegt_dyn`, `did_imputation`, `eventstudyinteract` and `bacondecomp`. Supporting packages: `reghdfe`, `ftools`, `avar`, `boottest`, `coefplot` and `event_plot`.

## Diagnosing the Problem: Goodman-Bacon Decomposition

```stata
* Installed once, interactively, into repado (see stata-shared): bacondecomp

* Decompose TWFE into component 2x2 DiD comparisons
bacondecomp outcome, ddetail stub(bacon_)

* Visualize: look for negative weights and heterogeneous estimates
scatter bacon_estimate bacon_weight, ///
    yline(`twfe_coef', lcolor(red) lpattern(dash)) yline(0)
```

**When is TWFE valid?** Only when treatment effects are homogeneous across units and time, and there are no dynamic effects.

## Data Structure Requirements

All modern DiD packages need:

```stata
* Key variables:
* - unit_id: Panel identifier
* - year: Time period
* - treatment_year: Year unit FIRST receives treatment, and 0 for
*   never-treated units (csdid drops a row whose gvar() is missing)
* - outcome: Outcome variable
assert !missing(treatment_year)
bysort unit_id (treatment_year): assert treatment_year[1] == treatment_year[_N]

* Create binary treatment indicator
generate treated = (year >= treatment_year & treatment_year > 0)
```

`did_imputation` is the exception: it reads a missing date as never treated, and a date of 0 as treated from period 0, so give it a copy of `treatment_year` with never-treated units left missing (see its section below).

---

## csdid: Callaway and Sant'Anna (2021)

Estimates group-time ATTs (ATT(g,t)) and aggregates them flexibly.

### Syntax

```stata
csdid outcome [covariates], ///
    ivar(unit_id) ///           // Panel identifier
    time(time_var) ///          // Time variable
    gvar(first_treat_var) ///   // First treatment period (0 for never-treated)
    [method(dr|reg|ipw)] ///    // Estimation method
    [notyet | nevertreated] /// // Comparison group; notyet is the default
    [base_period(universal|varying)] /// // Base period of pre-treatment cells
    [rseed(#)]                  // Seed of the bootstrap
```

**Key options (csdid 2.0):**
- `method(dr)`: Doubly robust (the default); version 1's `method(dripw)` is accepted and mapped to it
- `method(reg)`: Regression-based (faster)
- `method(ipw)`: Inverse probability weighting
- `notyet`: Never-treated and not-yet-treated units as controls (the default)
- `nevertreated`: Only never-treated units as controls; this changes the estimand
- `base_period(universal)` (the default) or `base_period(varying)`: how pre-treatment periods are compared; `long` and `long2` are deprecated aliases of `base_period(universal)` and do not choose the controls
- `reps(#)`, `rseed(#)`: bootstrap replications (default 1000) and seed; the bootstrap is the default, so set `rseed()` whenever a number is reported
- `analytical`: influence-function standard errors instead of the bootstrap

### Basic Usage

```stata
csdid wage_outcome age grade, ///
    ivar(idcode) time(year) gvar(treatment_year) ///
    method(dr) notyet rseed(20261204)
```

### Aggregation (estat commands)

```stata
* Pre-trend test: csdid prints it below the ATT(g,t) table
display "Pre-trend p-value: " e(wald_pvalue)

* Overall ATT
estat simple
matrix simple_att = r(table)
local att = simple_att[1,1]
local se = simple_att[2,1]

* By treatment cohort; csdid_plot draws the aggregation just computed
estat group
csdid_plot

* By calendar time
estat calendar
csdid_plot

* Event study, posted in e(b) and e(V) and stored
estat event, window(-5 10) post
estimates store cs_event
csdid_plot
```

### Sensitivity to Control Group

```stata
* Compare not-yet-treated vs never-treated
csdid outcome, ivar(id) time(year) gvar(treat_year) method(dr) notyet rseed(20261204)
estat simple
local att_notyet = r(table)[1,1]

csdid outcome, ivar(id) time(year) gvar(treat_year) method(dr) nevertreated rseed(20261204)
estat simple
local att_never = r(table)[1,1]

display "Not-yet: " `att_notyet' "  Never: " `att_never'
```

---

## did_multiplegt_dyn: de Chaisemartin and D'Haultfoeuille (2020)

Heterogeneity-robust estimator with built-in placebo tests and dynamic effects. Can handle treatment switchers.

The SSC `did_multiplegt` is now a wrapper that needs a mode, `did_multiplegt (dyn) Y G T D`, and stops with "Invalid syntax" on the old form; its authors do not recommend the old mode. Call `did_multiplegt_dyn` directly. Its standard errors are analytical, so it takes no bootstrap replications. Without `_no_updates` it reinstalls itself from SSC in about 1 run in 100, and the draw that decides this changes Stata's random-number state; pin its version with `repado` (from `repkit`) instead.

### Syntax

```stata
did_multiplegt_dyn outcome unit_id time_var treatment_var, ///
    [effects(#)] ///            // Effects from the first treated period on
    [placebo(#)] ///            // Number of pre-treatment placebos
    [cluster(varname)] ///      // Cluster variable
    [controls(varlist)] ///     // Time-varying controls
    [trends_nonparam(varlist)] ///  // Nonparametric trends by a coarser group
    [only_never_switchers] ///  // Only never-switchers as controls
    [_no_updates]               // No self-update from SSC
```

### Basic Usage

```stata
did_multiplegt_dyn price hospital_id year merged, ///
    effects(6) placebo(3) cluster(hospital_id) _no_updates

* Results stored in e(): Effect_1 is the first treated period
forvalues k = 1/6 {
    display "Effect `k': " e(Effect_`k') " (" e(se_effect_`k') ")"
}
forvalues k = 1/3 {
    display "Placebo `k': " e(Placebo_`k') " (" e(se_placebo_`k') ")"
}
```

### Joint Placebo Test

```stata
did_multiplegt_dyn price hospital_id year merged, ///
    effects(6) placebo(3) cluster(hospital_id) _no_updates

* Reported when two or more placebos are asked for
display "Joint placebo p-value: " e(p_jointplacebo)
```

### Plotting Dynamic Effects

```stata
* did_multiplegt_dyn draws the event-study graph itself (graph_off turns it off).
* For your own graph, build a dataset of the results by hand
preserve
clear
local n_placebo = 3
local n_effects = 6
set obs `= `n_placebo' + `n_effects''
generate period = _n - `n_placebo' - 1
generate estimate = .
generate se = .

forvalues k = 1/`n_placebo' {
    local row = `n_placebo' - `k' + 1
    replace estimate = e(Placebo_`k') in `row'
    replace se = e(se_placebo_`k') in `row'
}
forvalues k = 1/`n_effects' {
    local row = `n_placebo' + `k'
    replace estimate = e(Effect_`k') in `row'
    replace se = e(se_effect_`k') in `row'
}

generate ci_lower = estimate - <critical_value> * se
generate ci_upper = estimate + <critical_value> * se

twoway (scatter estimate period) (rcap ci_lower ci_upper period), ///
    xline(-0.5, lcolor(red) lpattern(dash)) yline(0) ///
    xtitle("Periods Relative to Treatment") ytitle("Effect") legend(off)
restore
```

### Saving Results

```stata
did_multiplegt_dyn price hospital_id year merged, ///
    effects(6) placebo(3) cluster(hospital_id) _no_updates ///
    save_results("did_multiplegt_output")
* Creates did_multiplegt_output.dta
```

---

## did_imputation: Borusyak, Jaravel, and Spiess (2021)

Imputation-based approach: imputes counterfactual outcomes for treated units using untreated observations. Most efficient estimator under homoskedasticity.

### Syntax

```stata
did_imputation outcome unit_id time_var first_treat_var, ///
    [horizons(numlist)] ///     // Event times (e.g., 0/10)
    [pretrend(#)] ///           // Pre-treatment periods to test
    [autosample] ///            // Automatically balance sample
    [minn(#)] ///               // Min obs per group-time
    [controls(varlist)] ///     // Control variables (partialled out)
    [cluster(varname)] ///      // Cluster SEs
    [wtr(varlist)] [sum]        // Weights that set the estimand; sum for a weighted sum
```

`first_treat_var` leaves never-treated units missing: `did_imputation` reads a missing date as never treated. With `treatment_year` coded 0 for them, as `csdid` needs, build `generate first_treatment = treatment_year if treatment_year > 0`.

### Basic Usage

```stata
did_imputation employed idcode year first_treatment, autosample minn(0)
```

### Event Study

```stata
did_imputation employed idcode year first_treatment, ///
    horizons(0/10) pretrend(5) autosample cluster(idcode)

* Plot
event_plot, ///
    default_look stub_lag(tau#) stub_lead(pre#) together ///
    graph_opt(xtitle("Periods Since Treatment") ytitle("Effect") xlabel(-5(1)10))
```

### Pre-trend Testing

```stata
did_imputation employed idcode year first_treatment, ///
    horizons(0/10) pretrend(5) autosample cluster(idcode)

* Joint test of pre-treatment coefficients
test pre1 pre2 pre3 pre4 pre5
```

### Aggregation Types

`did_imputation` 3.1 aggregates through weights on the treated rows, given in `wtr()`: each weight variable gives one weighted average (add `sum` for a weighted sum), and several in one call give each estimate with their joint covariance.

```stata
* Cohort-specific effects
levelsof first_treatment, local(cohorts)
foreach g of local cohorts {
    generate wtr_c`g' = (first_treatment == `g')
}
did_imputation employed idcode year first_treatment, wtr(wtr_c*) autosample

* Calendar-time effects
levelsof year if year >= first_treatment, local(years)
foreach t of local years {
    generate wtr_t`t' = (year == `t')
}
did_imputation employed idcode year first_treatment, wtr(wtr_t*) autosample
```

---

## Stata 18 Built-in Commands: hdidregress and xthdidregress

For staggered adoption with heterogeneous effects, Stata 18 added `hdidregress` (repeated cross-sections) and `xthdidregress` (panel data), each with four estimators: TWFE, RA, IPW and AIPW. `didregress` and `xtdidregress` date from Stata 17 and fit the standard DiD: they have no AIPW, IPW or RA estimator, and `estat aggregation` does not run after them.

### Syntax

```stata
* Panel data, xtset first; hdidregress has the same form, with time() added
xthdidregress estimator (outcome [covariates]) (treatment_var [covariates]), ///
    group(unit_id) ///
    [controlgroup(never | notyet)] ///   // never is the default
    [vce(cluster varname)]
```

- `estimator` is one of `twfe`, `ra`, `ipw` or `aipw`
- Covariates in the outcome model: for TWFE, RA and AIPW
- Covariates in the treatment model: for IPW and AIPW
- `treatment_var` is binary: 1 for observations under treatment

### Usage

```stata
* AIPW (doubly robust) on panel data; group() also sets the clusters
xtset state year
xthdidregress ///
    aipw (outcome gdp_growth) (treated gdp_growth), group(state)

* Post-estimation aggregations
estat aggregation              // Overall ATET
estat aggregation, dynamic     // By time since treatment (event study)
estat aggregation, cohort
estat aggregation, time
estat atetplot                 // ATETs of each cohort over time
```

**Advantages:** Official support, multiple estimators, clean post-estimation.
**Limitations:** Stata 18 or later, fewer diagnostics than specialized packages.

---

## eventstudyinteract: Sun and Abraham (2021)

Interaction-weighted estimator avoiding negative weights.

```stata
* Installed once, interactively, into repado (see stata-shared): eventstudyinteract

* eventstudyinteract reads a never-treated unit from a missing cohort() value (help
* eventstudyinteract), while treatment_year here is 0 for such a unit, as csdid needs
generate first_treat = treatment_year if treatment_year > 0
generate rel_time = year - first_treat            // missing when the unit is never treated
generate byte never_treated = missing(first_treat)

* Relative-time indicators, as in the TWFE event study; event time -1 is the omitted base.
* eventstudyinteract interacts them with the cohorts itself.
forvalues k = 5(-1)2 {
    generate byte lead`k' = (rel_time == -`k')
}
forvalues k = 0/10 {
    generate byte lag`k' = (rel_time == `k')
}

eventstudyinteract outcome lead5-lead2 lag0-lag10, ///
    absorb(unit_id year) ///
    cohort(first_treat) ///
    control_cohort(never_treated) ///
    vce(cluster unit_id)

* The estimates are in e(b_iw) and e(V_iw), not e(b)
event_plot e(b_iw)#e(V_iw), default_look stub_lag(lag#) stub_lead(lead#) ///
    graph_opt(xtitle("Event Time") ytitle("Effect"))
```

---

## Stacked Event Study (Manual)

Stack separate datasets per cohort, each with its own never-treated control group.

```stata
levelsof treatment_year if treatment_year > 0, local(cohorts)
tempfile stacked
local first = 1

foreach cohort of local cohorts {
    preserve
    keep if treatment_year == `cohort' | treatment_year == 0
    generate stack_cohort = `cohort'
    generate double stack_id = unit_id * 10000 + `cohort'
    generate stack_reltime = year - `cohort'

    if `first' {
        save `stacked', replace
        local first = 0
    }
    else {
        append using `stacked'
        save `stacked', replace
    }
    restore
}

use `stacked', clear
isid stack_id year   // the stacked key is unique

* Create event time dummies (omit -1)
forvalues k = 5(-1)1 {
    generate lead`k' = (stack_reltime == -`k')
}
forvalues k = 0/10 {
    generate lag`k' = (stack_reltime == `k')
}

reghdfe outcome lead* lag*, absorb(stack_id stack_cohort#year) cluster(unit_id)
```

---

## When to Use Each Package

| Scenario | Package | Why |
|----------|---------|-----|
| Single treatment period | Any / TWFE | All equivalent |
| Flexible aggregation needed | `csdid` | Group, calendar, event study aggregations |
| Built-in placebos + dynamics | `did_multiplegt_dyn` | Comprehensive diagnostics |
| Maximum efficiency | `did_imputation` | Lowest SEs under homoskedasticity |
| Official Stata 18, staggered adoption | `xthdidregress` / `hdidregress` | Integrated post-estimation |
| Cohort-specific event studies | `eventstudyinteract` | Transparent weights |
| Teaching / transparency | Stacked event study | Easy to explain |

**Decision rule:** If staggered adoption, always use at least one robust method. Report TWFE alongside for comparison. If estimates diverge, heterogeneity is present and TWFE is biased.

---

## Event Study Setup

```stata
* Relative time variable
generate event_time = year - treatment_year
replace event_time = -1000 if missing(treatment_year) | treatment_year == 0

* Event time dummies (omit -1 as reference)
forvalues k = 10(-1)2 {
    generate lead`k' = (event_time == -`k')
}
forvalues k = 0/10 {
    generate lag`k' = (event_time == `k')
}
```

### Binning Distant Endpoints

```stata
generate event_time_binned = event_time
replace event_time_binned = -10 if event_time < -10 & event_time != -1000
replace event_time_binned = 10 if event_time > 10
```

### Testing Pre-Trends

```stata
* Joint test of all pre-treatment coefficients
test lead10 lead9 lead8 lead7 lead6 lead5 lead4 lead3 lead2

* Or after csdid, the pre-trend test it prints below the ATT(g,t) table:
display "Pre-trend p-value: " e(wald_pvalue)
```

---

## Standard Errors and Clustering

**General rule:** Cluster at the level of treatment assignment or higher.

### By Package

```stata
* csdid: clusters at the ivar() level; its bootstrap is the default, seeded with rseed()
csdid outcome, ivar(id) time(year) gvar(g) rseed(12345)

* did_multiplegt_dyn: explicit cluster; analytical SEs
did_multiplegt_dyn outcome id year treat, effects(6) cluster(state_id) _no_updates

* did_imputation: cluster option; it reads a missing date as never treated
generate first_treat = g if g > 0
did_imputation outcome id year first_treat, autosample cluster(id)

* didregress: standard vce()
didregress (outcome) (treat), group(id) time(year) vce(cluster state_id)
```

### Few Clusters (< 30)

```stata
version 19
set seed 20261204
* Wild cluster bootstrap (install boottest)
* Installed once, interactively, into repado (see stata-shared): boottest
reghdfe outcome treatment, absorb(unit_id year) cluster(state_id)
boottest treatment, cluster(state_id) boottype(wild) reps(9999)
```

### Two-Way Clustering

```stata
reghdfe outcome treatment, absorb(unit_id year) vce(cluster state_id year)
```

---

## Side-by-Side Comparison of All Estimators

```stata
* 1. TWFE
reghdfe outcome treated x1 x2, absorb(unit_id year) cluster(unit_id)
local est1 = _b[treated]

* 2. Callaway-Sant'Anna
csdid outcome x1 x2, ivar(unit_id) time(year) gvar(treatment_year) method(dr) notyet rseed(20261204)
estat simple
local est2 = r(table)[1,1]

* 3. did_multiplegt_dyn
did_multiplegt_dyn outcome unit_id year treated, effects(1) cluster(unit_id) _no_updates
local est3 = e(Effect_1)

* 4. did_imputation, with never-treated units left missing
generate first_treat = treatment_year if treatment_year > 0
did_imputation outcome unit_id year first_treat, autosample cluster(unit_id)
local est4 = _b[tau]

* 5. Stata 18 built-in for panel data: xthdidregress
xtset unit_id year
xthdidregress ///
    aipw (outcome x1 x2) (treated x1 x2), group(unit_id)
estat aggregation
local est5 = r(b)[1,1]

* Compare
display "TWFE: " `est1'
display "CS:   " `est2'
display "DM:   " `est3'
display "DI:   " `est4'
display "HDID: " `est5'
```

---

## Complete Workflow Template (csdid)

```stata
version 19
clear all
set seed 98765

use "your_data.dta", clear

* 1. TWFE baseline
reghdfe outcome treated covars, absorb(unit_id year) vce(cluster unit_id)
local twfe = _b[treated]

* 2. Bacon decomposition
bacondecomp outcome, ddetail

* 3. Main estimation; treatment_year is 0 for never-treated units
csdid outcome covars, ivar(unit_id) time(year) gvar(treatment_year) ///
    method(dr) notyet rseed(20261204)
display "Pre-trend p-value: " e(wald_pvalue)   // Pre-trend test

* 4. Aggregations
estat simple                              // Overall ATT
estat group                               // By cohort
estat event, window(-5 10) post           // Event study
estimates store es

* 5. Plots
csdid_plot

* 6. Robustness: never-treated controls
csdid outcome covars, ivar(unit_id) time(year) gvar(treatment_year) ///
    method(dr) nevertreated rseed(20261204)
estat simple

* 7. Robustness: alternative methods
csdid outcome covars, ivar(unit_id) time(year) gvar(treatment_year) ///
    method(reg) notyet rseed(20261204)
estat simple

csdid outcome covars, ivar(unit_id) time(year) gvar(treatment_year) ///
    method(ipw) notyet rseed(20261204)
estat simple
```

## Pre-Publication Checklist

- [ ] Test parallel trends (visual + formal: the pre-test `csdid` prints, `e(wald_pvalue)`)
- [ ] Show event study plot
- [ ] Report Goodman-Bacon decomposition (if staggered)
- [ ] Use at least one heterogeneity-robust estimator
- [ ] Report treatment effect dynamics
- [ ] Cluster standard errors at treatment level
- [ ] Check robustness to control group choice (not-yet vs never)
- [ ] Report number of treated/control units and cohort sizes
