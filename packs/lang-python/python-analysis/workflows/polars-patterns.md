# polars Patterns

The polars forms of survey work: reading with types, cleaning, merges, reshaping and weighted estimates. The base rules of `python-shared` hold in every block (what one row is, `stop_on_missing`, seeds and order); this file does not repeat them. Behaviour marked measured was run on polars 2.2.

## Reading with Types

Read every code as text, so that "01" keeps its leading zero, and give each column its type when the file is read. `read_csv` and `scan_csv` take `schema_overrides`; `read_parquet` and `scan_parquet` do not, so cast after reading. Then turn a NaN into a null in the float columns, so that one check finds both.

```python
import polars as pl
import polars.selectors as cs

SCHEMA: dict[str, pl.DataType] = {
    "hhid": pl.String,
    "region_code": pl.String,
    "year": pl.Int32,
    "welfare": pl.Float64,
    "weight": pl.Float64,
    "hh_size": pl.Int32,
}

df = pl.read_csv("data/survey.csv", schema_overrides=SCHEMA)
df = pl.read_parquet("data/survey.parquet").cast(SCHEMA)
df = df.with_columns(cs.float().fill_nan(None))
```

A year read as text in one file and as a number in another makes a join of the two stop with an error, and a filter on it too (measured). Check the types of each file before a join or a stack:

```python
def validate_schema(df: pl.DataFrame, expected: dict[str, pl.DataType]) -> None:
    """Raise when a column is absent or has another type than expected."""
    absent = [name for name in expected if name not in df.columns]
    if absent:
        raise ValueError(f"absent columns: {absent}")
    wrong = {name: str(df.schema[name]) for name in expected if df.schema[name] != expected[name]}
    if wrong:
        raise TypeError(f"columns of another type than expected: {wrong}")
```

Read only the columns needed: `pl.read_parquet(path, columns=[...])`, or `.select(...)` on a scan.

## Selecting, Filtering, Sorting

```python
df.select("hhid", "welfare")
df.select(pl.col("^income_.*$"))  # a regular expression
df.select(pl.exclude("temp_col"))
df.filter((pl.col("age") > 30) & pl.col("region_code").is_in(["01", "02"]))
df.sort("region_code", "year", descending=[False, True])
```

A filter on welfare or on the weight drops rows of the estimate. That is a drop rule: only where the user's plan names one, and in the form `python-shared` gives, with a warning of the count and the share of the weight.

## New Columns

One `with_columns` for several columns, so polars computes them in one pass:

```python
df = df.with_columns(
    log_welfare=pl.col("welfare").log(),  # a zero gives -inf, a negative NaN (measured): check welfare > 0 first
    # <poverty_line>: in <ppp_year> PPP dollars per person per day, the unit of welfare
    is_poor=pl.col("welfare") < <poverty_line>,
    year=pl.col("year").cast(pl.Int32),
)
```

A plain comparison keeps a missing welfare missing: its result is null, not false (measured). `pl.when(...).then(True).otherwise(False)` puts a missing welfare in the `otherwise` branch, so it counts as not poor. For bands, send the missing values to null first. The chain needs its lines in ascending order, since each `when` takes only the rows that the ones above it left; check the order before the chain:

```python
# <lowest_line> < <middle_line> < <highest_line>, each in <ppp_year> PPP dollars per person per day
lines = [<lowest_line>, <middle_line>, <highest_line>]
if lines != sorted(set(lines)):
    raise ValueError(f"the band lines must be strictly ascending: {lines}")
band = (
    pl.when(pl.col("welfare").is_null()).then(None)
    .when(pl.col("welfare") < <lowest_line>).then(pl.lit("below the lowest line"))  # <ppp_year> PPP dollars per person per day
    .when(pl.col("welfare") < <middle_line>).then(pl.lit("below the middle line"))  # <ppp_year> PPP dollars per person per day
    .when(pl.col("welfare") < <highest_line>).then(pl.lit("below the highest line"))  # <ppp_year> PPP dollars per person per day
    .otherwise(pl.lit("above the highest line"))
)
df = df.with_columns(band=band)
```

A NaN is not null, and a comparison of a NaN with a line is false: a NaN welfare counts as not poor (measured). The `fill_nan(None)` at reading turns it into a null, which `stop_on_missing` then finds.

## Weighted Estimates by Group

One row per household here, with a household weight: a share of people weights each row by the weight times the household size (`python-shared`). An unweighted `mean()`, `median()` or `quantile()` is the wrong estimate on survey data; a weighted median or quantile needs a weighted method.

```python
stop_on_missing(df, ["welfare", "weight", "hh_size"])
person_weight = pl.col("weight") * pl.col("hh_size")
# <poverty_line>: in <ppp_year> PPP dollars per person per day, the unit of welfare
poor = pl.col("welfare") < <poverty_line>
by_region = (
    df.group_by("region_code", "year")
    .agg(
        headcount=(poor * person_weight).sum() / person_weight.sum(),
        mean_welfare=(pl.col("welfare") * person_weight).sum() / person_weight.sum(),
        people=person_weight.sum(),
        households=pl.len(),
    )
    .sort("region_code", "year")
)
```

A missing welfare or weight raises; a drop rule warns with the count and the share of the weight (see `python-shared`).

`group_by` returns its groups in a different order each run. The `.sort()` after it (or `maintain_order=True`) makes the table the same each run, which `cg.py repro` and a test that compares tables need.

## Joins

State what must match, and count what did not before going on. `validate=` stops on a key that repeats where it must not (`"1:1"`, `"1:m"`, `"m:1"`, `"m:m"`). An anti join gives the rows of the left table with no match:

```python
unmatched = df.join(regions, on="region_code", how="anti")
if unmatched.height:
    raise ValueError(f"{unmatched.height} households have a region code that the region table lacks")
df = df.join(regions, on="region_code", how="left", validate="m:1")
```

Where the plan allows unmatched rows, log their count in place of the `raise`. A key of several columns: `on=["country", "year"]`.

A full join without `coalesce=True` returns two key columns, `hhid` and `hhid_right`, so code that reads `hhid` gets a null for each row found only on the right. With it, one key column (measured):

```python
both = rounds_a.join(rounds_b, on="hhid", how="full", coalesce=True, validate="1:1")
```

## Reshaping

```python
long = df.unpivot(
    index="hhid",
    on=["welfare_2020", "welfare_2021", "welfare_2022"],
    variable_name="round",
    value_name="welfare",
)
wide = long.pivot(on="round", index="hhid", values="welfare")
```

Leave `aggregate_function` out of `pivot`: with it, two values for the same key become their mean without a word; without it, polars stops with an error (measured).

## Ordered Windows

A lag, a growth rate or a running sum depends on the order of the rows. Give the order in `over()`: without `order_by`, a panel stored as 2022, 2020, 2021 gives the 2020 row the 2022 value as its lag.

```python
if df.select("hhid", "year").is_duplicated().any():
    raise ValueError("hhid and year do not identify one row each")
df = df.with_columns(
    welfare_lag=pl.col("welfare").shift(1).over("hhid", order_by="year"),
    welfare_growth=pl.col("welfare").pct_change().over("hhid", order_by="year"),
    welfare_running=pl.col("welfare").cum_sum().over("hhid", order_by="year"),
    rank_in_region=pl.col("welfare").rank().over("region_code", "year"),
)
```

## Large Data: Lazy, Streaming, Several Files

Lazy mode reads nothing until `.collect()`, and pushes filters and column choices into the scan, so it reads less. Collect once, at the end of the chain.

```python
surveys = (
    pl.scan_parquet("data/surveys/*.parquet")  # a pattern: polars reads the files in sorted order (measured)
    .filter(pl.col("year") >= 2010)
    .select(list(SCHEMA))
    .with_columns(cs.float().fill_nan(None))
    .collect()
)
```

- `.collect()`: the result fits in memory. This is the default.
- `.collect(engine="streaming")`: the data are larger than memory and the result is a DataFrame; polars works in chunks.
- `.sink_parquet(path)`: the result goes to disk without being held in memory. Sort on the key first, `.sort("hhid", "year").sink_parquet(path)`, so the file is the same each run.

A pattern given to `scan_parquet` expects the same columns in every file, and survey rounds often differ (a new column, a renamed one). Then read each file, check it, and stack with `how="diagonal"`, which fills an absent column with nulls and stops on a column whose type differs between files (measured). The relaxed form of `diagonal` turns a number column into text without a warning: do not use it on survey data.

```python
from pathlib import Path

frames = []
for path in sorted(Path("data/surveys").glob("*.parquet")):
    frame = pl.read_parquet(path)
    validate_schema(frame, SCHEMA)
    frames.append(frame)
surveys = pl.concat(frames, how="diagonal")
```

A type that changed between rounds on purpose is cast, by name, before the check: `frame.cast({"year": pl.Int32})`.

## Speed

- Measure before changing code for speed. `lf.explain()` gives the plan polars will run, after its optimizations; `uv run python -m cProfile -s cumtime <script>.py` gives the time by function; `memray` (`uv add --dev memray`) the memory.
- Expressions run in parallel, in compiled code. A Python loop over `iter_rows()`, `.map_elements()` with a lambda, and a round trip through `.to_pandas()` do the same work row by row: write the expression, such as `(pl.col("income") * 1.1).alias("income_adj")`.
- Scan many files with one pattern, or `pl.concat` of their scans, and collect once; not `.collect()` inside a loop.
