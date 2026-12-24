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
stop_on_missing(df, ["welfare", "weight"])
if df.is_empty():
    raise ValueError("a regional mean needs at least one person")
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

The R skill `r-visualization` asks for `theme_wb` by chart type, named
WBCOLORS or World Bank scales, a source in the caption, round line ends,
bar width 0.66 and 300 dpi. Aggregate before plotting. No public Python
equivalent was verified. The [PyPI package called wbplot](https://pypi.org/project/wbplot/)
draws brain surfaces. This plotnine example approximates the style.
Pass the project's approved region colors and the actual source. Use
the R package when exact theme output is required.

```python
from plotnine import aes, element_blank, geom_line, ggplot, labs, scale_color_manual, theme, theme_bw

# One aggregate per region and year. The rate is a share from zero to one.
chart = (
    ggplot(series, aes(x="year", y="poverty_rate", color="region"))
    + geom_line(size=1, lineend="round")
    + scale_color_manual(values=region_colors)
    + labs(title="Poverty by region", y="Share of people below the line", x="Year", caption=source)
    + theme_bw()
    + theme(panel_border=element_blank(), panel_grid_minor=element_blank(),
            panel_grid_major_x=element_blank(), legend_position="bottom")
)
chart.save("poverty_trends.png", width=8, height=5, dpi=300)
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

### A dated copy of World Bank data

For the [Poverty and Inequality Platform](https://pip.worldbank.org/api)
(PIP), try the public list of releases at
`https://api.worldbank.org/pip/v1/versions`. Supply that URL and the
retrieval date as inputs to a separate download step. Keep the complete
query, source, date and release in the data register. A release and a
retrieval date are different. For estimates also record the population,
unit, line and PPP vintage from the plan. Do not rely on service defaults.

```python
import json
from datetime import date
from pathlib import Path

import httpx


def save_versions(url: str, folder: Path, retrieved: date) -> Path:
    """Save one dated list of releases. Refuse to overwrite a copy."""
    target = folder / f"pip-versions-{retrieved.isoformat()}.json"
    with httpx.Client(timeout=30, headers={"User-Agent": "example-client"}) as client:
        response = client.get(url)
        response.raise_for_status()
        versions = response.json()
        if not isinstance(versions, list) or not versions or not all(
            isinstance(row, dict) and "version" in row for row in versions
        ):
            raise ValueError("expected a list of PIP releases")
        with target.open("xb") as out:
            out.write(response.content)
    return target


# Analysis step. Supply the saved path as an input and run offline.
versions = json.loads(saved_path.read_bytes())
```
