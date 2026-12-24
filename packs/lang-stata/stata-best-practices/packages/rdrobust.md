# Working with rdrobust and related packages

Run the blocks in order. Pin `rdrobust` for estimation, bandwidth selection
and plots. The later examples also use `rddensity`, `lpdensity` for the density
plot, `rdlocrand` for randomization inference and `rdmulti` for multiple cutoffs.
See [regression discontinuity](../references/regression-discontinuity.md)
for the design assumptions and a check of the fuzzy estimator.

## A known jump

The running variable measures distance from the cutoff. School-level shocks
affect everyone at a school. Treatment adds two points.

```stata
version 19
clear
set seed 10854
set obs 160
generate long school_id = _n
generate double shock = rnormal(0,.2)
expand 20
bysort school_id: generate pupil = _n
isid school_id pupil
generate double running_var = 40*runiform()-20
generate double baseline = rnormal()
generate byte eligible = running_var >= 0
generate double outcome = shock + .1*baseline + .05*running_var + 2*eligible + rnormal(0,.25)
rdrobust outcome running_var, p(1) q(2) vce(cluster school_id) all
ereturn list
```

## Extract the estimate and its uncertainty

Pair the bias-corrected jump with the robust interval. The conventional
estimate can differ from the center of that interval. Here the interval is
symmetric. Check the center and the number of observations used on each side.

```stata
local jump = e(tau_bc)
local se = e(se_tau_rb)
local lower = e(ci_l_rb)
local upper = e(ci_r_rb)
assert !missing(`jump', `se', `lower', `upper', e(pv_rb))
assert abs((`lower'+`upper')/2 - `jump') < 1e-6
display "Jump " `jump' "  Robust standard error " `se' "  p " e(pv_rb)
display "Observations on each side " e(N_h_l) " and " e(N_h_r)
```

## Bandwidth selection

The main bandwidth `h` fits the jump. A second bandwidth `b` estimates
bias. The option `rho()` sets the ratio `h/b`. Supplying only `h()`
sets the two widths equal here. Keep both selected values to reproduce
the automatic fit. Use the same clustering throughout.

```stata
rdbwselect outcome running_var, vce(cluster school_id) all
local h = e(h_mserd)
local b = e(b_mserd)
local cer = e(h_cerrd)
assert !missing(`h', `b', `cer')
display "Point estimation width " `h' "  Coverage error width " `cer'
rdrobust outcome running_var, h(`h') b(`b') vce(cluster school_id)
assert abs(e(tau_bc)-`jump') < 1e-6
```

`mserd` targets mean squared error in the point estimate. `cerrd` targets
coverage error in the interval. `msetwo` selects widths separately by side.
Report both widths. Try scaling the estimation and bias widths together.

```stata
local bw_multipliers "0.5 0.75 1 1.25 1.5"
foreach factor of local bw_multipliers {
    quietly rdrobust outcome running_var, h(`=`h'*`factor'') b(`=`b'*`factor'') ///
        vce(cluster school_id)
    display "Scale " `factor' "  Jump " e(tau_bc) "  Interval " e(ci_l_rb) " to " e(ci_r_rb)
}
foreach method in mserd cerrd msetwo {
    quietly rdrobust outcome running_var, bwselect(`method') vce(cluster school_id)
    display "`method'  Left " e(h_l) "  Right " e(h_r) "  Jump " e(tau_bc)
}
```

## Visual checks

Plot averages in score bins with a local linear fit near the threshold.
A change in a baseline variable deserves investigation. Compare the estimate
with adjustment for that variable on the same sample.

```stata
rdplot outcome running_var if abs(running_var) <= `h', h(`h') p(1) ///
    kernel(triangular) nbins(12 12) graph_options(xtitle("Distance from cutoff"))
rdrobust baseline running_var, vce(cluster school_id)
rdrobust outcome running_var, covs(baseline) vce(cluster school_id)
```

## Density at the threshold

Check whether the score density jumps. Investigate rounding or strategic
reporting before drawing conclusions about manipulation. The score draws in
this example are independent even within schools.

```stata
rddensity running_var, plot graph_opt(title("Score density around eligibility"))
local z = e(T_q)
local p = e(pv_q)
assert !missing(`z', `p')
assert abs(`p'-2*normal(-abs(`z'))) < 1e-6
display "Density test " `z' "  p " `p'
```

## Local randomization

A randomization test needs a defensible assignment mechanism within a
chosen window. Here use a separate outcome whose untreated value is
independent of the score. Fix the window in advance. Conditional on the
number eligible inside it, the random score draws make the assignments
exchangeable. Test the sharp null of no effect for any pupil.

```stata
generate double experimental = baseline + 2*eligible
rdrandinf experimental running_var, wl(-1) wr(1) reps(999) seed(3421)
local observed = r(obs_stat)
local p = r(randpval)
quietly summarize experimental if inrange(running_var,0,1), meanonly
local right = r(mean)
quietly summarize experimental if running_var >= -1 & running_var < 0, meanonly
assert abs(`observed'-(`right'-r(mean))) < 1e-6
display "Difference " `observed' "  Simulated tail share " `p'
```

A zero simulated share means that no draw reached the observed statistic.
It does not imply that the exact probability is zero.

## Multiple cutoffs

Suppose two regions use different thresholds. Reconstruct the uncentered
score, retaining one numeric cutoff per observation. Compare the separate
jumps before interpreting the pooled result. Here use the independent
experimental outcome so that the school shock does not enter the comparison.

```stata
generate cutoff = cond(school_id <= 80,50,60)
generate double score = running_var + cutoff
assert eligible == (score >= cutoff)
rdmc experimental score, c(cutoff)
```
