---
derived-from: "own work"
---

# Survey estimates

Read `python-shared` first. Use its `stop_on_missing` for the frame in use.
Record the population, the unit of a row and what the weights count. For a
total, weights must expand to the population. Rescaling them to sum to one
preserves a mean but loses the population total.

## Choices to get from the plan

- Match welfare and <poverty_line> in <ppp_year> PPP dollars per person per day.
  Counting people at the line changes the headcount. Their gap is zero either way.
- A first crossing takes the first sorted value whose cumulative weight
  reaches the requested share. At an exact boundary Stata's `_pctile`
  averages that value and the next. With equal weights on 1, 2, 3 and 4
  the two medians are 2 and 2.5. Other rules use interpolation between
  values and can differ even away from a boundary. Use the plan's rule.
  Neither an ordinary polars quantile nor a row rank accounts for the weights.
- To measure the income of a bottom group, split the weight at the boundary
  to hit its exact size, or keep ties together and report the actual size.
  Taking everyone at the cutoff can enlarge the group. Use per-person income
  for income shares. With consumption these are consumption shares.
- Keeping zeros in a Gini counts people with no income. Excluding them
  changes the population. A zero total leaves the relative Gini undefined.
  Negative values can take it above one. The shared check stops on them.
  Resolve corrections or a separate signed-income method before continuing.
  Trimming removes observations. Capping changes amounts. Neither is automatic.
  Follow the shared warning rule before any planned exclusion.

## Test of one specified method

Only for a plan using a strict line, the first crossing for the median, an
exact bottom third and a population Gini with zeros kept. Change the method
and its test together for other plans. Decimal weights can round an exact
half just below the cutoff, and the rounding grows with the number of
rows. For this test, count a shortfall of at most one part in a trillion
of the cutoff as equality, or a little more in a file with thousands of
rows. This can also treat a real difference that small as a tie. Sort equal incomes by weight so a
change in row order leaves the addition order fixed.

The Lorenz curve traces cumulative income
against cumulative population. Include its origin. The Gini is one minus
twice the area beneath it, on a scale from zero to one.

The Foster–Greer–Thorbecke measures average over **the whole population**.
FGT0 is the share below the line. FGT1 averages the proportion of the line
missing. FGT2 averages its square. People above the line contribute zeros.

```python
import numpy as np
import pytest


def estimates(df, line: float) -> dict[str, float]:
    """One row per household. Count people using household weight times household size."""
    stop_on_missing(df, ["welfare", "weight", "hh_size"])
    y, weight, size = (df[c].to_numpy().astype(float) for c in ("welfare", "weight", "hh_size"))
    w = weight * size
    if not len(y) or not np.isfinite(line) or line <= 0:
        raise ValueError("need people and a positive finite line")
    if not np.isfinite(w).all() or (size <= 0).any() or (size % 1 != 0).any():
        raise ValueError("need positive whole household sizes and finite weights")
    order = np.lexsort((w, y))
    total_weight = w[order].sum()
    total = np.dot(w, y)
    if not np.isfinite(total) or total <= 0 or not np.isfinite(total_weight):
        raise ValueError("need finite population and positive finite income for shares")
    poor = y < line
    gap = np.maximum(1 - y / line, 0)
    cumulative = np.cumsum(w[order])
    cutoff = 0.5 * total_weight * (1 - max(1e-12, len(y) * np.finfo(float).eps))
    population = np.r_[0, cumulative / total_weight]
    income = np.r_[0, np.cumsum((w * y)[order]) / total]
    return {
        "total": total, "mean": total / total_weight,
        "median": y[order[np.searchsorted(cumulative, cutoff, side="left")]],
        "fgt0": np.average(poor, weights=w),
        "fgt1": np.average(gap, weights=w),
        "fgt2": np.average(gap**2, weights=w),
        "gini": 1 - 2 * np.trapezoid(income, population),
        "bottom_third": np.interp(1 / 3, population, income),
    }


def test_decimal_weights():
    # One row per household of one person. Seven of fourteen reach half the weight.
    import polars as pl

    df = pl.DataFrame({"welfare": range(1, 15), "weight": [0.1] * 14, "hh_size": [1] * 14})
    for rows in (df, df.reverse()):
        assert estimates(rows, line=10)["median"] == pytest.approx(7)


def test_household_estimates():
    # One row per household. Person-level estimates with a made-up line in the units of welfare.
    import polars as pl

    line = 40
    df = pl.DataFrame({"welfare": [10, 20, 40, 60], "weight": [1, 2, 1, 1], "hh_size": [1, 1, 1, 2]})
    # Six people earn 10, 20, 20, 40, 60, 60. Gaps are 3/4, 1/2, 1/2 and three zeros.
    # The first two earn 30 of 210. Unordered pairwise differences sum to 390.
    expected = {
        "total": 210, "mean": 35, "median": 20, "bottom_third": 0.14285714285714285,
        "fgt0": 0.5, "fgt1": 0.2916666666666667, "fgt2": 0.17708333333333334,
        "gini": 0.30952380952380953,
    }
    assert estimates(df, line) == pytest.approx(expected)
```

On one row per person use the person weight directly. For pandas use its
shared check and `pd.DataFrame` in the test. The arithmetic is unchanged.
See the World Bank definitions of the [poverty gap](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/SI.POV.LMIC.GP)
and [Gini index](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/SI.POV.GINI)
(the latter reports the index multiplied by 100).

## Standard errors and subpopulations

A stratum is a group sampled separately. A primary sampling unit (PSU) is
a cluster drawn in the first stage. Use the design in the survey manual.
Here each stratum has two PSUs, with distinct IDs across strata and no
finite population correction. If a stratum has one PSU, stop for the plan.
A certainty unit contributes no first-stage variance. Combining similar
strata changes the comparison group. Centering on the overall mean uses a
different reference. These assumptions can change the standard error.

Use the whole sample even for a subgroup. In this test no member comes
from PSU 2. Filtering first would erase that PSU. With pandas, convert to
polars at this boundary. Use the polars check below.

```python
import polars as pl
import pytest
import svy

# One row per person. The person weight already counts people.
persons = pl.DataFrame({
    "stratum": [1, 1, 1, 1, 2, 2, 2, 2], "psu": [1, 1, 2, 2, 3, 3, 4, 4],
    "welfare": [1, 3, 2, 6, 3, 5, 6, 10], "weight": [1, 1, 2, 2, 1, 1, 2, 2],
    "member": [1, 0, 0, 0, 1, 0, 1, 1], "x": [0, 1, 0, 1, 0, 1, 0, 1],
})
stop_on_missing(persons, ["stratum", "psu", "weight", "welfare", "member"])
design = svy.Design(stratum="stratum", psu="psu", wgt="weight")
sample = svy.Sample(persons, design)
whole = sample.estimation.mean(y="welfare").to_polars()
part = sample.estimation.mean(y="welfare", where=pl.col("member") == 1).to_polars()
assert whole.select("est", "se").row(0) == pytest.approx((5, 1.178511302))
assert part.select("est", "se").row(0) == pytest.approx((6, 2.013840996))
```

Checked with svy 2026.1.1 and Stata 19.5 using `svyset psu [pw=weight], strata(stratum)`,
`svy: mean welfare` and `svy, subpop(member): mean welfare`. The means
(60/12 and 36/6) and standard errors agree. **The subgroup intervals differ.**
Degrees of freedom determine how far the interval extends. Python used one,
Stata used two. Check the plan before reporting intervals. For Stata's
convention run the full design there with [subpop()](https://www.stata.com/manuals/svysubpopulationestimation.pdf).
For other designs verify the package against the survey's published example.

## Headcount and standard error from household rows

Use the four households from the first test. The plan for this example
counts people strictly below the made-up line. Give the design the number
of people each row represents. The mean of the zero or one indicator is
the headcount. Keep every household in the design.

```python
# Continue with polars, svy and pytest above. One row per household.
households = pl.DataFrame({
    "stratum": [1, 2, 1, 2], "psu": [1, 2, 3, 4],
    "welfare": [10, 20, 40, 60], "weight": [1, 2, 1, 1], "hh_size": [1, 1, 1, 2],
})
line = 40
stop_on_missing(households, ["stratum", "psu", "welfare", "weight", "hh_size"])
if (households["hh_size"] <= 0).any():
    raise ValueError("household sizes must be positive")
households = households.with_columns(
    person_weight=pl.col("weight") * pl.col("hh_size"),
    poor=(pl.col("welfare") < line).cast(pl.Int8),
)
hh_design = svy.Design(stratum="stratum", psu="psu", wgt="person_weight")
rate = svy.Sample(households, hh_design).estimation.mean(y="poor").to_polars()
assert rate.select("est", "se").row(0) == pytest.approx((0.5, 0.37267799625))
```

Three of the six represented people are poor. Stata 19.5 gave the same
rate and standard error with `svyset psu [pw=person_weight], strata(stratum)`
and `svy: mean poor`. Using household weights alone would give the share
of households, 3/5.
