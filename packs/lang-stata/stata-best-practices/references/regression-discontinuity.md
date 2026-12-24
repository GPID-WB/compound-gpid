# Regression discontinuity

A rule grants a benefit at a score of 70. Compare outcomes just above and
below that cutoff. The causal argument requires the potential outcomes to
vary smoothly through 70 without the rule. Look for sorting, other policies
using 70 and changes in who is observed. The result is local to the cutoff.

Run the blocks in order with pinned copies of `rdrobust` and `rddensity`.
See [package examples](../packages/rdrobust.md) for bandwidths, inference
and multiple cutoffs.

## Sharp design

In a sharp design crossing the threshold determines treatment. Here the
outcome rises smoothly with the score and jumps by two at 70.
Center the score once so that every subsequent cutoff is in the same units.

```stata
version 19
clear
set seed 30592
set obs 2400
generate double test_score = 50 + 40*runiform()
generate double x = test_score - 70
assert !missing(x)
generate byte eligible = x >= 0
generate double baseline = rnormal() + .03*x
generate double y = .05*x + 2*eligible + rnormal(0,.25)
rdplot y x, p(1) nbins(20 20) ///
    graph_options(xtitle("Score minus 70") ytitle("Outcome"))
rdrobust y x, p(1) q(2) all
display "Estimated jump " e(tau_bc) "  Robust interval " e(ci_l_rb) " to " e(ci_r_rb)
```

The graph shows averages within bins and separate fitted curves.
For the estimate, use observations near the threshold. The bandwidth is the
distance from the cutoff used in the local fit. A wider window draws on
more observations but can mask curvature.

## Check a local fit directly

In a window of five points, give more weight to observations closer to
the cutoff. Fit separate slopes with a score-by-eligibility interaction.
At zero the coefficient on eligibility is the fitted jump. Compare this
with the conventional local linear estimate, before bias correction.

```stata
generate double w = 1 - abs(x)/5 if abs(x) < 5
regress y i.eligible##c.x [aw=w] if abs(x) < 5
local manual = _b[1.eligible]
rdrobust y x, h(5) p(1) kernel(triangular)
assert abs(e(tau_cl)-`manual') < 1e-6
```

## Check the design

The density test asks whether the distribution of the score jumps at zero.
A jump can have several causes, including rounding. Look for changes in
pre-treatment characteristics as well. A large p-value cannot establish
that people on the two sides are comparable.

```stata
histogram x, width(1) fraction xline(0)
rddensity x
rdrobust baseline x
rdrobust y x, covs(baseline)
```

Check fictitious cutoffs separately on each side. A fit across the real jump
could produce a misleading placebo result. Plan the locations in advance
and report all of them.

```stata
foreach c in -10 -5 5 10 {
    quietly rdrobust y x if (x < 0) == (`c' < 0), c(`c')
    display "False cutoff " `c' "  Jump " e(tau_bc) "  p " e(pv_rb)
}
```

In this simulation the p-value near +5 is about .044 even though the only
real jump is at zero. Looking at several tests creates several chances
to find an apparently unusual result.

Dropping a small interval around zero checks sensitivity to observations
very near the threshold. The fit then extrapolates across the resulting gap.
This cannot by itself resolve deliberate sorting.

```stata
foreach hole in 0 .25 .5 {
    quietly rdrobust y x if abs(x) >= `hole', h(5) b(8)
    display "Excluded radius " `hole' "  Jump " e(tau_bc)
}
```

## Fuzzy design

Now eligibility raises the probability of receipt from .2 to .8.
Receipt adds two to the outcome. The expected jump in the outcome is
therefore 1.2. For a local effect among those induced to participate,
assume eligibility affects the outcome only through receipt, nobody
switches away from treatment because of eligibility and the first stage
(the jump in receipt) is nonzero.

```stata
set seed 8722
generate byte received = runiform() < .2 + .6*eligible
generate double outcome = .05*x + 2*received + rnormal(0,.25)
rdrobust received x, h(5) b(8)
local first = e(tau_cl)
rdrobust outcome x, h(5) b(8)
local reduced = e(tau_cl)
rdrobust outcome x, h(5) b(8) fuzzy(received)
assert abs(e(tau_cl)-`reduced'/`first') < 1e-6
display "Receipt jump " `first' "  Outcome jump " `reduced' "  Ratio " e(tau_cl)
```

The ratio check uses identical windows and the conventional estimates.
Use the joint fuzzy fit for uncertainty. A small or imprecise first stage
makes a ratio hard to interpret.

## Change in slope

A kink is a change in slope. Here the slope rises from .1 to .4 without
a jump in the level. `deriv(1)` estimates the difference in first derivatives.

```stata
set seed 6749
generate double kink = .1*x + .3*max(x,0) + rnormal(0,.1)
rdrobust kink x, deriv(1) p(2) q(3)
rdplot kink x, p(2) nbins(20 20)
```

For a score with few distinct values, check how many values support each
fit. More observations at the same value do not fill a gap in the score.
For a geographic boundary, check that nearby points on opposite sides
are comparable along the boundary as well as in their distance from it.
