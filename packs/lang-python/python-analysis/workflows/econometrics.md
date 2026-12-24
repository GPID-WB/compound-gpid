---
derived-from: "own work"
---

# Weighted regression and clustered errors

Start with [pyfixest](https://pyfixest.org/reference/estimation.api.feols.feols.html)
when moving from R's fixest. Both use `feols`. A formula such as
`welfare ~ x | district + year` removes district and year fixed effects,
the differences common to each district or year. Check singleton removal,
the sample and the number of fitted parameters before comparing errors.

Here the test uses the eight people in [Survey estimates](survey-estimates.md#standard-errors-and-subpopulations).
Run that block first. One row per person. This separate regression test
treats the weights as analytic weights, giving more influence to more
precise observations. Frequency weights instead represent repeated rows.
Survey sampling weights account for selection. For survey inference keep
the strata and PSUs and use a survey estimator such as Stata's `svy: regress`.
Do not infer the weight type or clustering level from a column name.

For this comparison only, fit an intercept and a slope, without fixed
effects. Allow errors within each PSU to move together. Convert to pandas
at the statsmodels boundary. For pandas input use the pandas check and
set `d = persons`.

```python
import pyfixest as pf
import statsmodels.api as sm
from linearmodels.iv import IV2SLS

stop_on_missing(persons, ["welfare", "weight", "x", "psu"])
a = pf.feols("welfare ~ x", data=persons, weights="weight", weights_type="aweights",
             vcov={"CRV1": "psu"}, ssc=pf.ssc(k_adj=True, G_adj=True))
d = persons.to_pandas()
X = sm.add_constant(d[["x"]])
b = sm.WLS(d.welfare, X, weights=d.weight).fit(
    cov_type="cluster", cov_kwds={"groups": d.psu, "use_correction": True})
c = IV2SLS(d.welfare, X, None, None, weights=d.weight).fit(
    cov_type="clustered", clusters=d.psu, debiased=True)
for slope, se in [(a.coef()["x"], a.se()["x"]), (b.params["x"], b.bse["x"]),
                  (c.params["x"], c.std_errors["x"])]:
    assert (slope, se) == pytest.approx((10 / 3, 0.5543196128554))
```

[Stata](https://www.stata.com/manuals/rregress.pdf) 19.5 gave the same values
with `regress welfare x [aw=weight], vce(cluster psu)`. The slope is the
difference in weighted means, 40/6 minus 20/6. The uncorrected slope
variance is 16/81. Each fit multiplies the variance by
`G/(G-1) × (N-1)/(N-K)`, here `4/3 × 7/6` for four clusters, eight rows and
two coefficients. Take the square root for the standard error.

In pyfixest 0.70.1 the two switches here are `G_adj` and `k_adj`.
With fixed effects, `k_fixef="nonnested"` (the default) leaves out effects
nested within clusters when counting parameters. In a separate 200-row
test keeping the same sample (`fixef_rm="none"`), that gave a standard
error of 0.09265, while `k_fixef="full"` counted those effects and matched
Stata's `areg` at 0.09758.
[statsmodels](https://www.statsmodels.org/stable/generated/statsmodels.stats.sandwich_covariance.cov_cluster.html)
0.15 uses `use_correction` for both. In linearmodels 7.1 the
[IV covariance](https://bashtage.github.io/linearmodels/iv/iv/linearmodels.iv.covariance.ClusteredCovariance.html)
uses `debiased` for both. The two `None` arguments give ordinary weighted
least squares without instruments. Panel estimators have their own switches.
Matching standard errors alone does not establish matching p-values.
