# pandas Forms

For a project whose `dataframes` setting is `pandas`. The rules of `python-shared` hold unchanged; this file gives their pandas forms, measured on pandas 3.1. For the method behind each pattern, the polars files of this skill say the same in polars.

## pandas 3.0 Traps

- Copy-on-Write is the only mode. Chained assignment, such as `df["b"][df["a"] > 1] = 99`, changes nothing and gives only a `ChainedAssignmentError` warning. Assign in one step: `df.loc[df["a"] > 1, "b"] = 99`.
- Text columns have the `str` type, not `object`: test them with `pd.api.types.is_string_dtype(df["region"])`, not `dtype == object`.
- `sum()` and `mean()` skip a missing value without a word, so a weighted estimate on data with a missing weight is wrong with no error. `isna()` finds `None`, `NaN` and `pd.NA` alike.
- `groupby()` on a categorical column keeps only the groups that occur (`observed=True` is the default since 3.0).

## Reading

- Read codes as text, so that "01" keeps its leading zero: `pd.read_csv(path, dtype={"hhid": "str", "region": "str"})`.
- A list of files is sorted: `sorted(Path("data").glob("*.csv"))`.

## Missing Values Stop the Estimate

The pandas form of `stop_on_missing` in `python-shared`:

```python
import logging

import pandas as pd

logger = logging.getLogger(__name__)


def stop_on_missing(df: pd.DataFrame, columns: list[str]) -> None:
    """Raise when a column holds a missing value: isna() finds None, NaN and pd.NA alike."""
    for name in columns:
        missing = int(df[name].isna().sum())
        if missing:
            raise ValueError(f"{name}: {missing} missing or NaN values; an estimate needs none")
```

Where the user's plan names a rule to drop rows with a missing welfare, warn with their count and their share of the weight first:

```python
stop_on_missing(df, ["weight"])
missing = df["welfare"].isna()
share = df.loc[missing, "weight"].sum() / df["weight"].sum()
logger.warning("dropping %d rows with a missing welfare, a share of the weight of %.4f", int(missing.sum()), share)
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
