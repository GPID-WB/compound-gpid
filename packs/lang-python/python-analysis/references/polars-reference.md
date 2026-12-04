# polars Quick Reference

One expression per row. The base rules of `python-shared` hold: an estimate calls `stop_on_missing` first, the weight counts the right unit, a draw takes a seed, and an output is sorted before it is written.

## Core Operations

| Operation | Code |
|-----------|------|
| Read CSV, codes as text | `pl.read_csv(path, schema_overrides={"hhid": pl.String})` (else "01" becomes 1) |
| Read Parquet | `pl.read_parquet(path)`, then `.cast(SCHEMA)` (it takes no `schema_overrides`) |
| Lazy read | `pl.scan_csv(path)`, `pl.scan_parquet("data/*.parquet")` (files in sorted order) |
| Write | `df.sort("hhid").write_parquet(path)` |
| Select columns | `df.select("a", "b")` |
| Filter rows | `df.filter(pl.col("x") > 5)` |
| Add column | `df.with_columns(pl.col("x").alias("y"))` |
| Drop column | `df.drop("col")` |
| Rename | `df.rename({"old": "new"})` |
| Sort | `df.sort("col", descending=True)` |
| Group + agg | `df.group_by("g").agg(pl.col("x").sum()).sort("g")` (else the order changes each run) |
| Keys are unique | `if df.get_column("hhid").is_duplicated().any(): raise ValueError(...)` |
| Unique rows | `df.sort("hhid", "pid").unique(subset=["hhid"], keep="first", maintain_order=True)` |
| Sample rows | `df.sample(n=100, seed=20261204)` |
| Explode lists | `df.explode("list_col")` |
| Unnest struct | `df.unnest("struct_col")` |
| Rows, columns | `df.height`, `df.width`, `df.shape` |
| Schema | `df.schema` |
| Print plan | `lf.explain()` |
| Collect lazy | `lf.collect()`, or `lf.collect(engine="streaming")` for large data |
| Sink to file | `lf.sort("hhid").sink_parquet(path)` |

## Expressions

| Expression | Code |
|-----------|------|
| Column reference | `pl.col("name")` |
| Literal value | `pl.lit(42)` |
| Multiple columns | `pl.col("a", "b", "c")` |
| Regex columns | `pl.col("^income_.*$")` |
| All columns | `pl.all()` |
| Exclude | `pl.exclude("temp")` |
| By dtype | `pl.col(pl.Float64)` |
| Condition | `pl.when(condition).then(value).otherwise(default)`: a null condition takes `otherwise` |

## Aggregations

These are unweighted. The weighted form is in `python-shared`: weight times household size on household rows.

| Function | Code |
|----------|------|
| Mean, median | `pl.col("x").mean()`, `pl.col("x").median()` |
| Sum | `pl.col("x").sum()` |
| Min / Max | `pl.col("x").min()` / `.max()` |
| Std Dev | `pl.col("x").std()` |
| Count rows | `pl.len()` |
| Count non-null | `pl.col("x").count()` |
| First / Last | `pl.col("x").first()` / `.last()` (after a sort) |
| Quantile | `pl.col("x").quantile(0.5)` (no weights) |
| N unique | `pl.col("x").n_unique()` |

## Joins

Count the rows before and after, and the unmatched rows; log the counts or stop.

| Type | Code |
|------|------|
| Left | `a.join(b, on="k", how="left", validate="m:1")` |
| Inner | `a.join(b, on="k", how="inner", validate="1:1")` |
| Unmatched rows of `a` | `a.join(b, on="k", how="anti").height` |
| Full | `a.join(b, on="k", how="full", coalesce=True)` (else `k` and `k_right`) |
| Semi | `a.join(b, on="k", how="semi")` |
| Cross | `a.join(b, how="cross")` |

## Missing Values

In polars a NaN is not a null: `null_count()` does not count it, and `drop_nulls()` keeps its row. On a welfare or a weight, stop (`stop_on_missing`) instead of filling or dropping.

| Operation | Code |
|-----------|------|
| NaN to null | `pl.col("x").fill_nan(None)` (float columns, at load) |
| Is null / is NaN | `pl.col("x").is_null()` / `pl.col("x").is_nan()` |
| Null count | `pl.col("x").null_count()`; all columns: `df.select(pl.all().null_count())` |
| NaN count | `pl.col("x").is_nan().sum()` |
| Fill null | `pl.col("x").fill_null(strategy="forward")` (not on a welfare or a weight) |

## Types and Strings

| Operation | Code |
|-----------|------|
| Cast | `pl.col("x").cast(pl.Float64)`, `pl.String`, `pl.Int32` |
| Text to date | `pl.col("date_str").str.to_date("%Y-%m-%d")` |
| Lower case | `pl.col("name").str.to_lowercase()` |
| Contains | `pl.col("name").str.contains("pattern")` |
| Replace | `pl.col("name").str.replace("old", "new")` |
| Split | `pl.col("name").str.split(",")` |
| Strip, length | `pl.col("name").str.strip_chars()`, `.str.len_chars()` |

## Window Functions

A lag, a growth rate or a running sum depends on row order: give `order_by`.

```python
pl.col("x").mean().over("group")                        # group mean on each row
pl.col("x").rank().over("group")                        # rank within group
pl.col("x").shift(1).over("id", order_by="year")        # lag within id
pl.col("x").cum_sum().over("group", order_by="year")    # running sum within group
```

## Testing polars Output

```python
from polars.testing import assert_frame_equal

assert_frame_equal(result, expected, check_row_order=False)
```

## NumPy at the Boundary

For libraries that need numpy (statsmodels, scikit-learn). Convert where the call is; stay in polars elsewhere.

```python
import numpy as np
import numpy.typing as npt
import polars as pl

X: npt.NDArray[np.float64] = df.select("income", "age", "weight").to_numpy()
back = pl.from_numpy(X, schema=["income", "age", "weight"])
back = back.with_columns(pl.col("income", "weight").fill_nan(None))  # from_numpy keeps NaN as NaN, not null
```
