# Synthetic control with synth

A synthetic control is a weighted average of untreated units chosen to
resemble the treated unit before an intervention. Each comparison unit is
a donor. Choose donors that are unaffected by the intervention and exposed
to comparable shocks. Poor fit before treatment weakens the comparison.

Run the blocks in order with a pinned copy of `synth` and its platform
component. This example uses one treated plant. For several adoption dates,
see [staggered comparisons](did.md). Check the separate `synth_runner` help
before attempting an automated series of synthetic controls.

## Build a panel with a known effect

Plant 4 gains three units from month 9. No other plant gains. The plants
have different starting values and trends. Use only pre-treatment values
to construct the comparison.

```stata
version 19
clear
which synth
set seed 176
set obs 128
generate plant = ceil(_n/16)
generate month = mod(_n-1,16)+1
isid plant month
xtset plant month
generate double output = 20 + plant + month*plant/10 + rnormal(0,0.15) + 3*(plant==4 & month>=9)
generate double size = 10 + 2*plant + mod(plant,3)
```

## Predictors and treatment periods

Use two separate output predictors so that their order in time matters.
A single `output(2 8)` would use their average. The size predictor uses
the mean from months 1 through 8. Evaluate fit over those eight months
and save the paths for all sixteen.

```stata
local predictors output(2) output(8) size(1(1)8)
tempfile fit
synth output `predictors', trunit(4) trperiod(9) ///
    mspeperiod(1(1)8) resultsperiod(1(1)16) keep(`fit') replace
matrix W = e(W_weights)
matrix list W
matrix list e(V_matrix)
matrix list e(X_balance)
```

## Obtain and check donor weights

The first column of `W` holds plant identifiers. Only the second column
holds weights. The predictor weights in `e(V_matrix)` serve a different
purpose. They determine how much each predictor matters when fitting
the comparison.

```stata
mata: sum(st_matrix("W")[.,2] :> 0.001)
preserve
clear
svmat double W, names(w)
rename (w1 w2) (plant weight)
isid plant
assert plant != 4 & !missing(weight)
count if weight > .001
tempfile weights
save `weights'
restore
```

## Reconstruct the comparison

Multiply each donor's output by its weight and add within month. Use
the saved path to check the calculation. Keep the time series separate
from the donor columns in the results file. Their rows have different meanings.

```stata
preserve
keep if plant != 4
merge m:1 plant using `weights', assert(match) nogenerate
assert !missing(output,weight)
generate double contribution = weight*output
collapse (sum) rebuilt=contribution, by(month)
rename month _time
tempfile path
save `path'
use `fit', clear
keep if !missing(_time)
isid _time
merge 1:1 _time using `path', assert(match) nogenerate
assert abs(rebuilt-_Y_synthetic) < 1e-5
generate double gap = _Y_treated - _Y_synthetic
generate double square = gap^2
assert !missing(gap)
quietly summarize square if _time < 9, meanonly
display "Pre-treatment root mean squared error " sqrt(r(mean))
quietly summarize gap if _time >= 9, meanonly
display "Average post-treatment gap " r(mean)
twoway (line _Y_treated _time, sort) (line _Y_synthetic _time, sort), ///
    xline(8.5) legend(order(1 "Plant 4" 2 "Comparison"))
twoway line gap _time, sort xline(8.5) yline(0)
restore
```

## In-space placebos

Repeat the fit as if each plant had been treated. For a placebo, exclude
both that plant and the actual recipient from its donor pool. `counit()`
lists the donors to include. Use the same predictors and fitting method
for the actual and placebo gaps. A failed fit should stop the comparison.

Compare the root mean squared prediction error (RMSPE) after treatment
with its value before treatment. A near-zero denominator can give a large
ratio even for a small change. Inspect the gaps as well.

```stata
levelsof plant if plant != 4, local(controls)
matrix ratios = J(8,1,.)
tempfile placebo
forvalues j = 1/8 {
    local donors : list controls - j
    quietly synth output `predictors', trunit(`j') trperiod(9) counit(`donors') ///
        keep(`placebo') replace
    preserve
    use `placebo', clear
    keep if !missing(_time)
    generate double square = (_Y_treated - _Y_synthetic)^2
    assert !missing(square)
    quietly summarize square if _time < 9, meanonly
    local pre = r(mean)
    assert `pre' > 0 & !missing(`pre')
    quietly summarize square if _time >= 9, meanonly
    matrix ratios[`j',1] = sqrt(r(mean)/`pre')
    restore
}
preserve
clear
svmat double ratios
assert !missing(ratios1)
count if ratios1 >= ratios1[4]
display "Share at least as large as plant 4 " r(N)/_N
restore
```

This rank includes ties and the treated plant itself. With eight plants the
smallest possible share is one eighth. Interpret it as a descriptive comparison.
A formal randomization test would need a justified assignment mechanism and
a fitting rule appropriate to every reassignment.

## In-time placebo

Move the start back to month 6. Restrict the exercise to months before
the real start. Rebuild predictors using months before the fictitious date.

```stata
preserve
keep if month < 9
tempfile early
synth output output(2) output(5) size(1(1)5), trunit(4) trperiod(6) ///
    mspeperiod(1(1)5) resultsperiod(1(1)8) keep(`early') replace
use `early', clear
generate double gap = _Y_treated - _Y_synthetic
summarize gap if inrange(_time,6,8)
restore
```

## Sensitivity to donors and predictor weights

Leave plant 8 out, then return to the full pool with explicit predictor
weights. `customV()` takes one number per predictor. Finally try a nested
search over predictor weights. With `nested`, `allopt` tries additional
starting values and can take longer. Report how the fit changes.

```stata
synth output `predictors', trunit(4) trperiod(9) counit(1/3 5/7)
matrix list e(RMSPE)
synth output `predictors', trunit(4) trperiod(9) customV(1 2 1)
matrix list e(RMSPE)
synth output `predictors', trunit(4) trperiod(9) nested allopt
matrix list e(RMSPE)
```
