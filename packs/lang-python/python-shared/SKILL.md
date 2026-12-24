---
name: python-shared
description: "Read first for any Python work: before writing, reviewing or debugging .py or .ipynb code. Gives the pack's data frame setting (polars by default, pandas as a setting), which Python skill to load for analysis, tests or APIs, the base rules every script follows (missing values, weights, seeds, logging, no data rows printed), and the uv commands that run and check a project."
metadata:
  derived-from: "GPID-WB/compound-gpid@29b7a8720507c6a1a83686a6012004b79671ffd0:.github/instructions/python.instructions.md; GPID-WB/compound-gpid@29b7a8720507c6a1a83686a6012004b79671ffd0:.github/skills/cg-skill-python-best-practices/SKILL.md"
---

# Python: Where to Start, and Base Rules

Read this skill before any Python work. It holds the pack's setting, which other Python skill or file to read, the base rules that every Python file follows, and the commands that run and check a project. Its rules come from version 1's Python skill and `python.instructions.md`, with the wrong claims of the review of that skill fixed.

## Settings

A project records this pack's settings in `.cg-docs/config.json`, under `settings` → `lang-python`, and `cg.py status` prints them (such as `lang-python.dataframes=pandas`). A setting that is absent takes its default here.

| Setting | Default | What it does |
|---|---|---|
| `dataframes` | `polars` | The data frame library of new code and of the examples to follow. The other value is `pandas`, for a team or a codebase that works in pandas. Both are allowed; the rules below hold in both. |

## Which Python Skills to Load

- `python-analysis` for analysis work: reading survey files, cleaning, merges, reshaping, weighted estimates, and the choice of a package. Then read the files for the `dataframes` setting:
  - `polars` (the default, or the setting absent): `python-analysis/workflows/polars-patterns.md` and `python-analysis/references/polars-reference.md`.
  - `pandas`: `python-analysis/references/pandas-reference.md`.
  - Any other value: work as for `polars` and tell the user that the accepted values are `polars` and `pandas`.
- `python-testing` for tests with pytest: writing, reviewing or debugging them.
- `python-technical` for APIs with FastAPI, pydantic and httpx, for logging and errors, and for setting up a project with uv.
- When reviewing Python code, also read `python-shared/references/python-anti-patterns.md`; for style, type hints, docstrings and layout, `python-shared/references/python.instructions.md`.

## Base Rules

These are the traps that give a wrong number with no error. Each holds in every Python file.

### What one row is, and the weight

- Say what one row is, in the docstring of each function that estimates: one row per household, or one row per person; the weight; and the population the estimate counts.
- A person-level measure, such as the share of people who are poor, on a file with one row per household weights each row by the household weight times the household size. In a file with one row per person, the weight is used as it is. A household-level measure uses the household weight as it is.

### Missing values stop the estimate

- Require numeric welfare and weights. Reject infinity in every listed float column, including regressors. Keep text identifiers such as PSU codes. Check before fitting a model because a package can silently change the sample or give only a warning.

- An estimate stops with an error (`raise`) when a welfare or a weight it uses is missing, null or NaN, and when a welfare is negative or a weight is zero or negative. polars keeps the two apart: `is_null()` finds a null and `is_nan()` a NaN, `drop_nulls()` keeps NaN rows, and a NaN turns a sum into NaN. pandas `sum()` and `mean()` skip both without a word. So check both before each estimate, with `stop_on_missing` or its pandas form.
- Rows are dropped only where the user's own plan names the rule. Then the code first logs a warning with their count and their share of the weight; on rows of households, the weight times the household size, so that the share is a share of people. Never `fill_null(0)` on a welfare: it makes households with zero welfare.

```python
import logging

import polars as pl

logger = logging.getLogger(__name__)


def stop_on_missing(df: pl.DataFrame, columns: list[str], welfare: str = "welfare", weight: str = "weight") -> None:
    """Reject missing or infinite inputs. Require numeric welfare >= 0 and weight > 0 when listed."""
    for name in columns:
        col = df.get_column(name)
        nans = col.is_nan().sum() if col.dtype.is_float() else 0
        if col.null_count() or nans:
            raise ValueError(f"{name}: {col.null_count()} null and {nans} NaN values; an estimate needs none")
        if col.dtype.is_float() and col.is_infinite().any():
            raise ValueError(f"{name}: infinite values")
        if name in (welfare, weight) and not col.dtype.is_numeric():
            raise ValueError(f"{name}: expected a numeric column")
    if welfare in columns and (negative := (df.get_column(welfare) < 0).sum()):
        raise ValueError(f"{welfare}: {negative} negative values; an estimate needs welfare >= 0")
    if weight in columns and (not_positive := (df.get_column(weight) <= 0).sum()):
        raise ValueError(f"{weight}: {not_positive} values <= 0; an estimate needs weight > 0")
```

```python
stop_on_missing(df, ["welfare", "weight", "hh_size"])  # one row per household
person_weight = pl.col("weight") * pl.col("hh_size")
mean_welfare = df.select((pl.col("welfare") * person_weight).sum() / person_weight.sum()).item()
```

Where the user's plan names a rule to drop rows with a missing welfare, here on rows of households, the share is of the weight times the household size, the share of people:

```python
stop_on_missing(df, ["weight", "hh_size"])  # one row per household
person_weight = pl.col("weight") * pl.col("hh_size")
missing = pl.col("welfare").is_null() | pl.col("welfare").is_nan()
share = df.select(person_weight.filter(missing).sum() / person_weight.sum()).item()
logger.warning("dropping %d households with a missing welfare, a share of people of %.4f", df.filter(missing).height, share)
df = df.filter(~missing)
```

### Seeds, order, clock and downloads

These are the forms that `cg.py repro` looks for.

- A draw takes a seed: `seed=` on the call (`df.sample(n=100, seed=20261204)`), or `pl.set_random_seed(<a seed>)` above the polars draws. For numpy, `rng = np.random.default_rng(<a seed>)`, and each draw from `rng`. In pandas, `random_state=<a seed>`. The work report records the seed.
- A file list is sorted: `sorted(Path("data").glob("*.parquet"))`, or the pattern given to `pl.scan_parquet`, which reads the files in sorted order.
- An output is sorted on its key before it is written, and a `group_by` keeps `maintain_order=True` or is sorted after.
- No clock read in an output or a file name; a date is an input. git keeps the versions.
- A download is saved once in the project, with its date and source in the data register, and the code reads that copy.
- `pyproject.toml`, `uv.lock` and `.python-version` are committed.

### Logging and errors

- A package or a script uses the standard `logging` module: `logger = logging.getLogger(__name__)`, with the values in the message (`logger.info("read %d rows", n)`). A script sets `logging.basicConfig` once, in its entry point.
- loguru is allowed in an application, such as an API or a command-line tool; `python-technical` shows both.
- `print()` only for a command-line tool's output. Never print or log data rows (`print(df)`, `.head()`): log counts and shares. Keep microdata rows out of error messages and test output too. Use made-up rows in tests. Check failure reports for values copied from local variables.
- Raise a specific exception with what was found and what was expected; never a bare `except:` or an `except` that passes, and no comment that silences a linter or a type check.

### Code

- `pandas` is a setting, not a fault. In pandas 3.0, chained assignment such as `df["b"][mask] = 99` changes nothing, and text columns have the `str` type; `python-analysis/references/pandas-reference.md` gives the forms.
- polars: expressions (`pl.col()`, `pl.when()`), never `.map_elements()` over rows; lazy `scan_*` with one `.collect()` where the data are large.
- `numpy` for array math; `plotnine` for charts; `pydantic` for data that crosses a boundary.
- Type hints on every public function (`str | None`); `ruff` for lint and format; `pathlib.Path` for paths; `snake_case` names, `UPPER_SNAKE_CASE` constants.

## Running and Checking a Project

These are the lines of the project's verification profile (`.cg-docs/verification.md`) and of a plan's checks:

- Run: `uv run python <entry>.py`.
- Doctor: `uv sync --locked`, which fails when `uv.lock` no longer matches `pyproject.toml`.
- Checks: `uv run pytest`.

A check must be able to fail: no `--exit-zero`, and no `python -O`, which also strips `assert` lines.
