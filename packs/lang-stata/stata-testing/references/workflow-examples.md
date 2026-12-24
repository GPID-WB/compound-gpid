# Workflow Examples: End-to-End Testing

Each example follows the same four-phase structure:
1. **Setup** — load data, validate inputs
2. **Execute** — run the analysis
3. **Verify** — assertions on results
4. **Reproduce** — reprun / reproducibility check

Examples focus on **testing the analysis**, not on performing it. Adapt the placeholders (file paths, variable names, thresholds) to your project.

---

## Example 1: Testing FGT Poverty Indices

**Domain**: Poverty measurement  
**Test goal**: Verify FGT0/FGT1/FGT2 satisfy mathematical properties and are reproducible.

```stata
version 19
/* ============================================================
   TEST: FGT Poverty Indices
   File: tests/test_poverty_indices.do
   Expected: "Tests passed: 6  Failed: 0"
   ============================================================ */

local tests_passed = 0
local tests_failed = 0

// ---- 1. SETUP ----
use "${root_data}/processed/survey_clean.dta", clear

* Validate inputs before any estimation
isid welfare_id
assert !missing(welfare)
assert !missing(weight)
assert weight > 0
assert welfare >= 0

// ---- 2. EXECUTE ----
preserve

* <lower_line>, below <upper_line>: <ppp_year> PPP dollars per person per day
local lower_line <lower_line>
* <upper_line>, above <lower_line>: <ppp_year> PPP dollars per person per day
local upper_line <upper_line>

* povdeco (SSC) returns r(fgt0) to r(fgt2); the poverty command (SSC) sets no r() results
quietly povdeco welfare [pw=weight], pline(`lower_line')
local fgt0 = r(fgt0)
local fgt1 = r(fgt1)
local fgt2 = r(fgt2)

* A missing result would pass every comparison below: stop on it first
assert !missing(`fgt0', `fgt1', `fgt2')

// ---- 3. VERIFY ----

* FGT0: headcount rate is a proportion
capture assert inrange(`fgt0', 0, 1)
if _rc {
    local ++tests_failed
    display as error "FAIL: FGT0 = `fgt0' not in [0,1]"
}
else {
    local ++tests_passed
    display as text  "PASS: FGT0 in [0,1]"
}

* FGT1 ≤ FGT0 (poverty gap ≤ headcount when no welfare is negative, as SETUP asserts)
capture assert `fgt1' <= `fgt0'
if _rc {
    local ++tests_failed
    display as error "FAIL: FGT1 (`fgt1') > FGT0 (`fgt0')"
}
else {
    local ++tests_passed
    display as text  "PASS: FGT1 ≤ FGT0"
}

* FGT2 ≤ FGT1 (severity ≤ gap when no welfare is negative)
capture assert `fgt2' <= `fgt1'
if _rc {
    local ++tests_failed
    display as error "FAIL: FGT2 (`fgt2') > FGT1 (`fgt1')"
}
else {
    local ++tests_passed
    display as text  "PASS: FGT2 ≤ FGT1"
}

* Monotonicity: higher line → weakly higher headcount
quietly povdeco welfare [pw=weight], pline(`upper_line')
local fgt0_upper = r(fgt0)

capture assert !missing(`fgt0_upper') & `fgt0_upper' >= `fgt0'
if _rc {
    local ++tests_failed
    display as error "FAIL: headcount at the upper line below the headcount at the lower line"
}
else {
    local ++tests_passed
    display as text  "PASS: monotonicity holds"
}

* Headcount is plausible for this context (not 0% or 100%)
capture assert `fgt0' > <minimum_expected_share>
if _rc {
    local ++tests_failed
    display as error "FAIL: FGT0 suspiciously low (`fgt0')"
}
else {
    local ++tests_passed
}

capture assert `fgt0' < 0.99
if _rc {
    local ++tests_failed
    display as error "FAIL: FGT0 suspiciously high (`fgt0')"
}
else {
    local ++tests_passed
}

restore

display as result _n "Tests passed: `tests_passed'  Failed: `tests_failed'"
assert `tests_failed' == 0

// ---- 4. REPRODUCE ----
// Run from project root: reprun "analysis/02_poverty.do"
// Expected: all three reprun columns = 0
```

---

## Example 2: Testing PPP Conversion

**Domain**: Data harmonization  
**Test goal**: Verify PPP conversion factors are aligned to correct vintage and conversion produces valid welfare values.

```stata
version 19
/* ============================================================
   TEST: PPP Conversion
   File: tests/test_ppp_conversion.do
   ============================================================ */

local tests_passed = 0
local tests_failed = 0

// ---- 1. SETUP ----
use "${root_data}/raw/survey_lcu.dta", clear

* Input validation
isid welfare_id
* ppp_<ppp_year>: PPP conversion factor of <ppp_year>, local currency units per PPP dollar
confirm numeric variable welfare_lcu weight ppp_<ppp_year>
assert !missing(welfare_lcu) if !missing(weight)
assert !missing(ppp_<ppp_year>)

// ---- 2. EXECUTE ----
preserve

local n_before = _N
* Apply PPP conversion
* welfare_lcu must be ANNUAL (LCU per year); / ppp_<ppp_year> converts to <ppp_year> PPP dollars; / 365 gives daily
gen double welfare_ppp = welfare_lcu / ppp_<ppp_year> / 365
assert welfare_ppp < 500 if !missing(welfare_ppp)    // plausibility: < $500/day

// ---- 3. VERIFY ----

* PPP factors are positive and in plausible range
count if ppp_<ppp_year> <= 0
capture assert r(N) == 0
if _rc {
    local ++tests_failed
    display as error "FAIL: non-positive PPP factors found"
}
else {
    local ++tests_passed
    display as text  "PASS: all PPP factors positive"
}

capture assert inrange(ppp_<ppp_year>, 0.01, 10000)
if _rc {
    local ++tests_failed
    display as error "FAIL: PPP outside [0.01, 10000]"
}
else {
    local ++tests_passed
    display as text  "PASS: PPP in plausible range"
}

* Converted welfare is non-negative
count if welfare_ppp < 0
capture assert r(N) == 0
if _rc {
    local ++tests_failed
    display as error "FAIL: `r(N)' negative welfare_ppp values"
}
else {
    local ++tests_passed
    display as text  "PASS: no negative welfare_ppp"
}

* No missing welfare_ppp where welfare_lcu is present
count if missing(welfare_ppp) & !missing(welfare_lcu)
capture assert r(N) == 0
if _rc {
    local ++tests_failed
    display as error "FAIL: missing welfare_ppp where lcu present"
}
else {
    local ++tests_passed
    display as text  "PASS: no unexpected missing in welfare_ppp"
}

* Row count unchanged (conversion must not drop rows)

assert _N == `n_before'
local ++tests_passed

restore

display as result _n "Tests passed: `tests_passed'  Failed: `tests_failed'"
assert `tests_failed' == 0

// ---- 4. REPRODUCE ----
// Verify the PPP conversion is deterministic:
// reprun "analysis/01_clean.do"    // should show Data Checksum = 0 for the gen line
```

---

## Example 3: Testing Survey-Weighted Estimates

**Domain**: Survey analysis  
**Test goal**: Verify survey design is correctly specified and weighted estimates are plausible.

```stata
version 19
/* ============================================================
   TEST: Survey-Weighted Mean Income
   File: tests/test_survey_estimates.do
   ============================================================ */

local tests_passed = 0
local tests_failed = 0

// ---- 1. SETUP ----
use "${root_data}/processed/survey_clean.dta", clear

* Validate survey design variables
confirm numeric variable psu strata weight
assert !missing(psu)
assert !missing(strata)
assert !missing(weight,welfare) & weight > 0

// ---- 2. EXECUTE ----
preserve

svyset psu [pw=weight], strata(strata)
svy: mean welfare

local mean_est  = e(b)[1,1]
local mean_se   = sqrt(e(V)[1,1])

* svy: mean stores no design effect; estat effects computes it and returns it in r(deff)
estat effects
local deff      = el(r(deff), 1, 1)    // (1,1) = first variable

// ---- 3. VERIFY ----

* Mean is positive
capture assert !missing(`mean_est') & `mean_est' > 0
if _rc {
    local ++tests_failed
    display as error "FAIL: non-positive mean welfare"
}
else {
    local ++tests_passed
    display as text  "PASS: mean welfare positive"
}

* Standard error is smaller than mean (CV < 100%)
capture assert `mean_se' < `mean_est'
if _rc {
    local ++tests_failed
    display as error "FAIL: SE >= mean (CV ≥ 100%)"
}
else {
    local ++tests_passed
    display as text  "PASS: SE < mean"
}

* Design effect is plausible (example bounds 0.5 to 30)
capture assert inrange(`deff', 0.5, 30)    // DEFF < 1 is valid for calibrated/post-stratified weights
if _rc {
    local ++tests_failed
    display as error "FAIL: DEFF = `deff' outside [0.5,30]"
}
else {
    local ++tests_passed
    display as text  "PASS: DEFF in plausible range"
}

* Sample size is adequate
capture assert e(N) >= 100
if _rc {
    local ++tests_failed
    display as error "FAIL: sample too small (N = `e(N)')"
}
else {
    local ++tests_passed
    display as text  "PASS: N = `e(N)'"
}

restore

display as result _n "Tests passed: `tests_passed'  Failed: `tests_failed'"
assert `tests_failed' == 0

// ---- 4. REPRODUCE ----
// A unique order helps reproduce saved data.
// bysort psu strata (welfare_id): gen obs_order = _n
// sort psu strata obs_order
// reprun "analysis/03_survey_means.do"
```

---

## Example 4: Testing a Difference-in-Differences Specification

**Domain**: Causal inference  
**Test goal**: Check pre-treatment differences and plausible effect bounds. A large p-value cannot establish parallel trends.

```stata
version 19
/* ============================================================
   TEST: DiD Specification
   File: tests/test_did.do
   ============================================================ */

local tests_passed = 0
local tests_failed = 0

// ---- 1. SETUP ----
use "${root_data}/processed/panel_clean.dta", clear

* Validate panel structure
isid district_id year
xtset district_id year

* Validate treatment assignment
assert inlist(treated, 0, 1)
assert !missing(treated)
assert !missing(outcome,controls,post_period)
bysort district_id (year): assert treated==treated[1]
local treatment_year = 2018    // adjust to actual treatment year

// ---- 2. EXECUTE ----
assert post_period==(year>=`treatment_year')
preserve

* Pre-treatment: test for differential changes
* Keep only pre-treatment periods and test year x treated interactions.
* Do NOT include i.pre_period alongside i.year — they are collinear and get dropped.
keep if year < `treatment_year'

regress outcome i.treated##i.year controls, ///
    vce(cluster district_id)

// ---- 3. VERIFY: Pre-trends ----

* Joint test of the pre-period interactions
testparm i.treated#i.year
local p_pretrend = r(p)

capture assert !missing(`p_pretrend') & `p_pretrend' > <significance_level>
if _rc {
    local ++tests_failed
    display as error "FAIL: pre-trends p = `p_pretrend' (review pre-trends)"
}
else {
    local ++tests_passed
    display as text  "PASS: pre-trends p = `p_pretrend'"
}

restore

* Post-treatment: estimate main DiD effect
preserve

regress outcome i.treated i.year 1.treated#1.post_period controls, ///
    vce(cluster district_id)

local b_did  = _b[1.treated#1.post_period]
local se_did = _se[1.treated#1.post_period]

* Treatment effect sign is positive (program expected to increase outcome)
capture assert !missing(`b_did',`se_did') & `se_did'>0 & `b_did' > 0
if _rc {
    local ++tests_failed
    display as error "FAIL: treatment effect negative (`b_did')"
}
else {
    local ++tests_passed
    display as text  "PASS: treatment effect positive"
}

* Treatment effect is statistically significant at the chosen level
test 1.treated#1.post_period = 0
capture assert r(p) < <significance_level>
if _rc {
    local ++tests_failed
    display as error "FAIL: treatment effect not significant (p = `r(p)')"
}
else {
    local ++tests_passed
    display as text  "PASS: treatment significant at the chosen level"
}

* Magnitude is plausible (< 50 pp for a binary outcome)
capture assert abs(`b_did') < 0.50
if _rc {
    local ++tests_failed
    display as error "FAIL: implausibly large effect (`b_did')"
}
else {
    local ++tests_passed
    display as text  "PASS: effect magnitude plausible"
}

* Sufficient observations
capture assert e(N) >= 200
if _rc {
    local ++tests_failed
    display as error "FAIL: N too small (N = `e(N)')"
}
else {
    local ++tests_passed
    display as text  "PASS: N = `e(N)'"
}

restore

display as result _n "Tests passed: `tests_passed'  Failed: `tests_failed'"
assert `tests_failed' == 0

// ---- 4. REPRODUCE ----
// Use a unique key for a reproducible row order.
// Sort by cluster before running:
// sort district_id year
// reprun "analysis/05_did.do"
```
