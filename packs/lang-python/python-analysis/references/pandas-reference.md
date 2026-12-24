# pandas Forms

For a project whose `dataframes` setting is `pandas`. The rules of `python-shared` hold unchanged; this file gives their pandas forms, measured on pandas 3.1. For the method behind each pattern, the polars files of this skill say the same in polars.

## pandas 3.0 Traps

- Copy-on-Write is the only mode. Chained assignment, such as `df["b"][df["a"] > 1] = 99`, changes nothing and gives only a `ChainedAssignmentError` warning. Assign in one step: `df.loc[df["a"] > 1, "b"] = 99`.
- Text columns have the `str` type, not `object`: test them with `pd.api.types.is_string_dtype(df["region"])`, not `dtype == object`.
- `sum()` and `mean()` skip a missing value without a word, so a weighted estimate on data with a missing weight is wrong with no error. `isna()` finds `None`, `NaN` and `pd.NA`, except a `NaN` in a column that pyarrow holds, as after `dtype_backend="pyarrow"`. Only `NaN` differs from itself, so the checks below also compare the column with itself.
- `groupby()` on a categorical column keeps only the groups that occur (`observed=True` is the default since 3.0).

## Reading

- Read codes as text, so that "01" keeps its leading zero: `pd.read_csv(path, dtype={"hhid": "str", "region": "str"})`.
- A list of files is sorted: `sorted(Path("data").glob("*.csv"))`.

## Missing Values Stop the Estimate

Use the same check as in `python-shared`. Welfare and weight must be
numeric. Check every listed float column for infinity, including
regressors. Text identifiers such as PSU codes are allowed.

```python
import logging

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


def stop_on_missing(df: pd.DataFrame, columns: list[str], welfare: str = "welfare", weight: str = "weight") -> None:
    """Reject missing or infinite inputs. Require numeric welfare >= 0 and weight > 0 when listed."""
    for name in columns:
        col = df[name]
        missing = int((col.isna() | (col != col)).sum())
        if missing:
            raise ValueError(f"{name}: {missing} missing or NaN values; an estimate needs none")
        floating = pd.api.types.is_float_dtype(col.dtype)
        if floating and np.isinf(col).any():
            raise ValueError(f"{name}: infinite values")
        if name in (welfare, weight) and not (floating or pd.api.types.is_integer_dtype(col.dtype)):
            raise ValueError(f"{name}: expected a numeric column")
    if welfare in columns and (negative := int((df[welfare] < 0).sum())):
        raise ValueError(f"{welfare}: {negative} negative values; an estimate needs welfare >= 0")
    if weight in columns and (not_positive := int((df[weight] <= 0).sum())):
        raise ValueError(f"{weight}: {not_positive} values <= 0; an estimate needs weight > 0")
```

Where the user's plan names a rule to drop rows with a missing welfare, warn with their count and their share first; here on rows of households, the share is of the weight times the household size, the share of people:

```python
stop_on_missing(df, ["weight", "hh_size"])  # one row per household
person_weight = df["weight"] * df["hh_size"]
missing = df["welfare"].isna() | (df["welfare"] != df["welfare"])
share = person_weight[missing].sum() / person_weight.sum()
logger.warning("dropping %d households with a missing welfare, a share of people of %.4f", int(missing.sum()), share)
df = df.loc[~missing]
```

## Estimates

One row per household, so a headcount of people weights each household by its weight times its household size:

```python
stop_on_missing(df, ["welfare", "weight", "hh_size"])
person_weight = df["weight"] * df["hh_size"]
# <poverty_line>: <ppp_year> PPP dollars per person per day, the unit of welfare
poor = df["welfare"] < <poverty_line>
headcount = (poor * person_weight).sum() / person_weight.sum()
```

## Merges and Reshaping

- State what must match, and count what did not: `df.merge(regions, on="region", how="left", validate="m:1", indicator=True)`, then count the rows whose `_merge` is `"left_only"`, and stop or log that count before going on.
- `pivot()` raises on a duplicate key; `pivot_table()` averages duplicates without a word. Use `pivot()`, or check the key with `df.duplicated(["hhid", "year"]).any()` first.

## Seeds and Order

- A draw takes a seed: `df.sample(n=100, random_state=20261204)`; for numpy, `rng = np.random.default_rng(20261204)` and each draw from `rng`.
- Sort on the key before writing: `df.sort_values(["hhid"]).to_parquet(path, index=False)`.

## Check the weight after grouping and merging

By default `groupby` drops missing keys, even with `observed=False`.
Keep them with `dropna=False` and show the weight needing review.
Unlike a SQL join, pandas can match two missing keys. Reject missing
lookup keys first. In this test the missing survey key stays unmatched.

```python
# One row per person. The missing region carries half the person weight.
df = pd.DataFrame({"region": ["n", "S", None], "weight": [1, 2, 3]})
regions = pd.DataFrame({"region": ["N", "S"], "label": ["North", "South"]})
stop_on_missing(df, ["weight"])
assert pd.api.types.is_string_dtype(df["region"])
df.loc[df["region"] == "n", "region"] = "N"
groups = df.groupby("region", dropna=False)["weight"].sum()
assert groups.sum() == 6 and groups[groups.index.isna()].item() == 3

if regions["region"].isna().any():
    raise ValueError("missing lookup key")
joined = df.merge(regions, on="region", how="left", validate="m:1", indicator=True)
unmatched = joined["_merge"] == "left_only"
assert unmatched.sum() == 1 and joined.loc[unmatched, "weight"].sum() == 3
```

Check the [pandas merge rules](https://pandas.pydata.org/docs/reference/api/pandas.merge.html).
In production stop on unexpected unmatched rows. Keep their count and
weight in the audit even if the plan permits them.
