# Test Scaffolding in Stata

Stata has no built-in test runner, but you can build reliable test harnesses with `preserve`/`restore`, `foreach` loops, `tempfile`, and a pass/fail counter pattern.

## Test Isolation with `preserve`/`restore`

Every test block that modifies data must wrap its changes in `preserve`/`restore` so subsequent tests start with the same dataset:

```stata
preserve

    // Test: FGT0 at one line is a proportion
    // <poverty_line>: <ppp_year> PPP dollars per person per day
    povdeco welfare [aw=weight], pline(<poverty_line>)
    assert !missing(r(fgt0))    // a missing result would pass the next check
    assert inrange(r(fgt0), 0, 1)

restore    // data is back to pre-test state for next test
```

`preserve` does not nest: a second `preserve` before the `restore` stops with r(621), "already preserved". To keep more than one copy of the data, use `tempfile` or frames.

The FGT checks here use `povdeco` (SSC), which returns `r(fgt0)`, `r(fgt1)` and `r(fgt2)`. The older `poverty` command (SSC) sets no `r()` results, so a check on its results compares missing values and passes whatever the data. Assert that each result is not missing before you compare it.

## Batch Testing with `foreach` Loops

```stata
* Test several poverty lines in one loop
local tests_passed = 0
local tests_failed = 0

preserve

* <line_1>, <line_2>, <line_3>: <ppp_year> PPP dollars per person per day, in any order (each is checked alone)
foreach z in <line_1> <line_2> <line_3> {
    quietly povdeco welfare [aw=weight], pline(`z')
    local fgt0 = r(fgt0)
    local fgt1 = r(fgt1)

    capture assert !missing(`fgt0') & inrange(`fgt0', 0, 1)
    if _rc {
        local ++tests_failed
        display as error "FAIL [z=`z']: FGT0 missing or out of range (FGT0 = `fgt0')"
    }
    else {
        local ++tests_passed
    }

    capture assert !missing(`fgt0', `fgt1') & `fgt1' <= `fgt0'
    if _rc {
        local ++tests_failed
        display as error "FAIL [z=`z']: FGT1 missing or above FGT0"
    }
    else {
        local ++tests_passed
    }
}

restore

display as result _n "Tests passed: `tests_passed'  Failed: `tests_failed'"
if `tests_failed' > 0 display as error "Some poverty-line tests failed — see above"
assert `tests_failed' == 0
```

## Temporary Files for Test State

Use `tempfile` to save intermediate results that need to persist across `preserve`/`restore` boundaries:

```stata
tempfile pre_test_data
save `pre_test_data'

// ... run tests that modify data ...

// Restore from tempfile instead of preserve/restore
use `pre_test_data', clear
```

Use `tempfile` when:
- You need a second copy of the data while it is already preserved (`preserve` does not nest)
- You want to compare the state before and after a transformation
- Tests run across multiple do-files that need a shared starting point

```stata
* Compare dataset before/after transformation
tempfile before_ppp after_ppp

preserve
    save `before_ppp'
restore

// Apply PPP conversion
do "${root_code}/transform/apply_ppp.do"
save `after_ppp'

// Load both and compare row counts
use `before_ppp', clear
local n_before = _N
use `after_ppp', clear
local n_after = _N
assert `n_after' == `n_before'    // transformation must not drop rows
```

## Pass/Fail Counter Pattern

The standard test harness pattern for a do-file. Keep the counts in the do-file that runs the checks. A helper program does not see the caller's locals, so a helper that adds 1 to the caller's counter with `c_local` sets it to 1 at each call; a helper can instead return its outcome in `r()`, and the caller adds it.

```stata
version 19
/* ============================================================
   TEST HARNESS: poverty_indices.do
   Run with: do "${root_code}/tests/test_poverty_indices.do"
   Expected: "Tests passed: N  Failed: 0"
   ============================================================ */

local tests_passed = 0
local tests_failed = 0

preserve

// --- Test 1: FGT0 is a proportion ---
// <lower_line>: <ppp_year> PPP dollars per person per day
povdeco welfare [aw=weight], pline(<lower_line>)
local fgt0_lower = r(fgt0)
local fgt1_lower = r(fgt1)
capture assert !missing(`fgt0_lower') & inrange(`fgt0_lower', 0, 1)
if _rc {
    local ++tests_failed
    display as error "FAIL: FGT0 missing or not in [0,1]"
}
else {
    local ++tests_passed
    display as text "PASS: FGT0 in [0,1]"
}

// --- Test 2: FGT1 ≤ FGT0 ---
capture assert !missing(`fgt0_lower', `fgt1_lower') & `fgt1_lower' <= `fgt0_lower'
if _rc {
    local ++tests_failed
    display as error "FAIL: FGT1 missing or above FGT0"
}
else {
    local ++tests_passed
    display as text "PASS: FGT1 ≤ FGT0"
}

// --- Test 3: FGT0 rises with the line ---
// <upper_line>, above <lower_line>: <ppp_year> PPP dollars per person per day
povdeco welfare [aw=weight], pline(<upper_line>)
local fgt0_upper = r(fgt0)
capture assert !missing(`fgt0_upper') & `fgt0_upper' >= `fgt0_lower'
if _rc {
    local ++tests_failed
    display as error "FAIL: headcount at the upper line below the headcount at the lower line"
}
else {
    local ++tests_passed
    display as text "PASS: monotonicity holds"
}

restore

// --- Final report ---
display as result _n "================================"
display as result    "Tests passed: `tests_passed'"
display as result    "Tests failed: `tests_failed'"
display as result    "================================"

assert `tests_failed' == 0
```

## Multi-File Test Runner

Create a master do-file that runs all test files and reports aggregate results:

```stata
version 19
/* ============================================================
   MASTER TEST RUNNER
   Run: do "${root_code}/tests/run_all_tests.do"
   ============================================================ */

local test_files ///
    "tests/test_data_validation.do" ///
    "tests/test_poverty_indices.do" ///
    "tests/test_ppp_conversion.do"

local total_passed = 0
local total_failed = 0

foreach f of local test_files {
    display as text _n "Running: `f'"
    capture do "`f'"
    if _rc {
        display as error "ERROR in `f': _rc = `_rc'"
        local ++total_failed
    }
    else {
        display as result "DONE: `f'"
    }
}

display as result _n "=========================="
display as result    "Total failed files: `total_failed'"
display as result    "=========================="
assert `total_failed' == 0
```

## Test Data Strategy

Use synthetic data for unit tests and production data for integration tests.

**Unit tests** (logic checks, formula validation): generate minimal synthetic data in-memory.
Never rely on a real survey file — it may not be present on every machine.

```stata
version 19
/* Unit test: generate 500 synthetic observations */
clear
set obs 500
set seed 42
gen welfare = runiform() * 100    // continuous, non-negative
gen weight  = runiform() + 0.1   // strictly positive
gen urban   = (runiform() > 0.5)

* Run and assert on synthetic data; 10 is a made-up line inside the made-up welfare (0 to 100)
povdeco welfare [aw=weight], pline(10)
assert !missing(r(fgt0))
assert inrange(r(fgt0), 0, 1)
```

**Integration tests**: use `preserve`/`restore` around a real survey file loaded by the master runner.
Keep integration test do-files in a separate folder (`tests/integration/`) to separate from unit tests.

## Test File Naming Convention

- Test files: `tests/test_<module>.do`
- Expected output files: `tests/expected/<module>_results.txt`
- Master runner: `tests/run_all_tests.do`

Keep test do-files short (under 100 lines). If a test file grows large, split by domain (data validation, estimation, output).
