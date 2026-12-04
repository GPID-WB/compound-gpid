# Package Decisions

When to reach for which tool. These are team conventions, not universal truths.
When in doubt, default to the simpler option and upgrade when you hit its limits.

---

## Data Manipulation: `polars` vs `numpy` vs `pandas`

| Situation | Use |
|-----------|-----|
| Any tabular data (rows × columns) | `polars` |
| Linear algebra, arrays of 3 or more dimensions, FFT | `numpy` |
| The project's `dataframes` setting is `pandas` | `pandas`, with [pandas Forms](pandas-reference.md) |
| A library needs pandas (`statsmodels`) | convert at the call only |
| Larger-than-memory data | `polars` lazy + `sink_parquet` |

`polars` is the default; `pandas` is a setting, not a fault (`python-shared`).
In a polars project, a library that needs pandas gets `df.to_pandas()` going in
and `pl.from_pandas(result)` coming out, at the call. `pl.from_pandas` turns
NaN into null.

```python
import numpy as np
import polars as pl

# numpy: linear algebra on a matrix
gram = X.T @ X

# polars: a table grouped by region; one row per person, the weight counts people
missing = df.select(pl.col("welfare", "weight").fill_nan(None).null_count()).sum_horizontal().item()
if missing:
    raise ValueError(f"{missing} missing or NaN values of welfare or weight; an estimate needs none")
if negative := df.select((pl.col("welfare") < 0).sum()).item():
    raise ValueError(f"welfare: {negative} negative values; an estimate needs welfare >= 0")
if not_positive := df.select((pl.col("weight") <= 0).sum()).item():
    raise ValueError(f"weight: {not_positive} values <= 0; an estimate needs weight > 0")
mean_by_region = (
    df.group_by("region")
    .agg(((pl.col("welfare") * pl.col("weight")).sum() / pl.col("weight").sum()).alias("mean_welfare"))
    .sort("region")
)
```

A missing welfare or weight, a negative welfare and a weight that is not positive raise; a drop rule warns with the count and the share of the weight (see `python-shared`).

---

## Visualization: `plotnine` vs `seaborn` vs `matplotlib`

| Situation | Use |
|-----------|-----|
| Publication-quality charts for reports/papers | `plotnine` |
| ggplot2 conventions (team familiarity) | `plotnine` |
| Quick EDA, statistical plots in notebooks | `seaborn` |
| Full layout control, custom figure assembly | `matplotlib` |
| Interactive charts (notebooks) | `plotly` (if needed — not default) |

**`plotnine` is the default** because the team knows ggplot2 from R. The
grammar is identical: `ggplot() + geom_*() + scale_*() + theme()`.

```python
# plotnine — publication quality, ggplot2-identical grammar
from plotnine import ggplot, aes, geom_line, geom_ribbon, scale_x_continuous, labs, theme_minimal

chart = (
    ggplot(df, aes(x="year", y="poverty_rate", color="region"))
    + geom_line(size=1)
    + geom_ribbon(aes(ymin="lower", ymax="upper", fill="region"), alpha=0.2)
    + scale_x_continuous(breaks=range(2010, 2024, 2))
    + labs(title="Poverty trends by region", y="Headcount ratio", x=None)
    + theme_minimal()
)
chart.save("output/poverty_trends.pdf", width=8, height=5, dpi=300)

# seaborn — quick EDA
import seaborn as sns
sns.histplot(df.to_pandas(), x="welfare", hue="region", bins=50)
```

---

## APIs: `FastAPI` vs `Flask` vs nothing

| Situation | Use |
|-----------|-----|
| New REST API | `FastAPI` |
| Async I/O, high concurrency | `FastAPI` |
| Auto OpenAPI docs needed | `FastAPI` |
| Legacy Flask codebase | `Flask` (don't mix) |
| Script called by another script | No HTTP — direct function call |
| Internal CLI tool | No HTTP — use `argparse` or `typer` |

`FastAPI` for a new API: it gives the OpenAPI page and pydantic checks.

---

## Data Validation: `pydantic` vs manual validation

| Situation | Use |
|-----------|-----|
| API request/response models | `pydantic` always |
| Config loaded from env/files | `pydantic-settings` |
| Data crossing a system boundary | `pydantic` |
| Internal function arguments | Type hints + `ValueError` in body |
| DataFrame schemas | `polars` schema + assertion |

**Rule:** validate with pydantic at boundaries (HTTP, config, files). Validate
with plain Python inside module boundaries.

```python
# pydantic for boundary validation (HTTP body, config)
from pydantic import BaseModel, Field

class SurveyConfig(BaseModel):
    country: str
    year: int = Field(ge=1990, le=2030)
    # no default: the plan gives <poverty_line> in <ppp_year> PPP dollars per person per day
    poverty_line: float = Field(gt=0)
    ppp_year: int

# plain Python for internal validation
def aggregate_welfare(df: pl.DataFrame, weight_col: str) -> pl.DataFrame:
    if weight_col not in df.columns:
        raise ValueError(f"Column '{weight_col}' not found")
    # ...
```

---

## Logging: `logging` vs `loguru` vs `print()`

| Situation | Use |
|-----------|-----|
| A package or a script | the standard `logging` module |
| An application (an API, a command-line tool) | `loguru` is allowed |
| A command-line tool's own output | `print()` |

Put the values in the message, so that they show in the log:
`logger.info("read %d rows for %s %d", n, country, year)`. loguru does not
receive standard `logging` records unless a handler sends them; the forms of
both are in `python-technical/workflows/logging-and-errors.md`.

---

## Environment Management: `uv` vs `poetry` vs `pip`

**Default: `uv`**: it is fast and writes `uv.lock`, which `uv sync --locked`
checks against `pyproject.toml`.

**Use `poetry` only if:** a project already uses it and migration isn't worth
the cost. New projects always use `uv`.

**Never use bare `pip` without a lockfile** for project work. `pip install`
without pinned versions creates non-reproducible environments.

```bash
# uv — preferred
uv add polars            # add dependency + update uv.lock
uv sync --locked         # install from uv.lock; fails when it is stale
uv run pytest            # run in project venv

# poetry — only for existing poetry projects
poetry add polars
poetry install
poetry run pytest
```

---

## HTTP Clients: `httpx` vs `requests`

| Situation | Use |
|-----------|-----|
| Inside a FastAPI async endpoint | `httpx.AsyncClient` |
| Script or sync context | `httpx.Client` |
| Code that already uses `requests` | `requests` |

`httpx` is close to `requests` and also async, but it does not follow
redirects unless told to (`follow_redirects=True`). Check the status, so that
an error page stops the run instead of being read as data. A download is saved
once in the project, with its date and source in the data register, and the
analysis reads that copy.

```python
from pathlib import Path

import httpx


def download(url: str, target: Path) -> None:
    with httpx.Client(follow_redirects=True, timeout=60) as client:
        response = client.get(url)
        response.raise_for_status()
    target.write_bytes(response.content)
```
