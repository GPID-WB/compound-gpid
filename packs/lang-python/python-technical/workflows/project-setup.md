# Python Project Setup

## Analysis Project (flat layout)

```
project-name/
├── src/
│   ├── cleaning.py
│   ├── analysis.py
│   └── utils.py
├── scripts/
│   └── run_analysis.py
├── tests/
│   ├── test_cleaning.py
│   └── test_analysis.py
├── data/                  # gitignored if large
├── output/
│   ├── figures/
│   └── tables/
├── pyproject.toml
├── README.md
└── .gitignore
```

## Package (src layout)

```
package-name/
├── src/
│   └── package_name/
│       ├── __init__.py
│       ├── cleaning.py
│       ├── analysis.py
│       └── utils.py
├── tests/
│   ├── conftest.py
│   ├── test_cleaning.py
│   └── test_analysis.py
├── pyproject.toml
├── README.md
└── .gitignore
```

## REST API (FastAPI)

```
api-name/
├── src/
│   └── api_name/
│       ├── __init__.py
│       ├── main.py          # App factory + lifespan
│       ├── config.py        # pydantic-settings
│       ├── dependencies.py  # Shared FastAPI dependencies
│       ├── exceptions.py    # Custom exception hierarchy
│       ├── logging.py       # loguru configuration
│       ├── routers/
│       │   ├── __init__.py
│       │   ├── health.py
│       │   └── data.py
│       ├── models/
│       │   ├── requests.py  # Pydantic request models
│       │   └── responses.py # Pydantic response models
│       └── services/        # Business logic — no FastAPI imports here
│           └── compute.py
├── tests/
│   ├── conftest.py          # TestClient fixture
│   └── test_routes.py
├── pyproject.toml
├── .env.example             # Template — never commit .env
└── .gitignore
```

See [API Patterns](api-patterns.md) for the full FastAPI conventions.

---

## pyproject.toml — Analysis Project

```toml
[project]
name = "project-name"
version = "0.1.0"
description = "Brief project description"
readme = "README.md"
requires-python = ">=3.11"
dependencies = [
    "polars>=2.2",
    "numpy>=1.26,<3.0",
    "plotnine>=0.13",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-cov",
    "ruff>=0.4",
    "memray",
]

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-v --tb=short"

[tool.ruff]
line-length = 88
target-version = "py311"

[tool.ruff.lint]
select = [
    "E",    # pycodestyle errors
    "F",    # pyflakes (undefined names, unused imports)
    "I",    # isort (import ordering)
    "W",    # pycodestyle warnings
    "UP",   # pyupgrade (rewrites to modern Python syntax — can be surprising)
    "B",    # flake8-bugbear (opinionated anti-patterns)
    "SIM",  # flake8-simplify
]
ignore = ["E501"]  # line length handled by formatter

[tool.ruff.format]
quote-style = "double"

[tool.pyright]
pythonVersion = "3.11"
typeCheckingMode = "basic"   # upgrade to "strict" for published packages
include = ["src"]
```

## pyproject.toml — FastAPI Project

```toml
[project]
name = "gpid-api"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.110",
    "uvicorn[standard]>=0.27",
    "pydantic>=2.0",
    "pydantic-settings>=2.0",
    "httpx>=0.27",           # async HTTP client
    "polars>=2.2",
    "loguru>=0.7",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-asyncio>=0.23",
    "ruff>=0.4",
]

[tool.pytest.ini_options]
testpaths = ["tests"]
asyncio_mode = "auto"        # required for async tests
addopts = "-v --tb=short"

[tool.ruff]
line-length = 88
target-version = "py311"

[tool.ruff.lint]
select = [
    "E",    # pycodestyle errors
    "F",    # pyflakes
    "I",    # isort
    "W",    # pycodestyle warnings
    "UP",   # pyupgrade
    "B",    # flake8-bugbear
    "SIM",  # flake8-simplify
]
ignore = ["E501"]

[tool.ruff.format]
quote-style = "double"

[tool.pyright]
pythonVersion = "3.11"
typeCheckingMode = "basic"
include = ["src"]
```

---

## Lockfile and Reproducibility

Commit `.python-version`, `pyproject.toml` and `uv.lock` together. Record
the Python version used. Run `uv sync --locked` in a clean checkout.
If it fails, reconcile the package declarations and lock file first.

Give the analysis one command, `uv run python scripts/run_analysis.py`,
that reads saved inputs and rebuilds every table and chart. Have it run
each notebook in a fresh Python session, top to bottom, for example with
`uv run jupyter nbconvert --execute --to notebook analysis.ipynb --output executed.ipynb`.
Lock the notebook tools and ipykernel with the analysis packages. Stop on
a cell error. Keep execution times out of published outputs.

Use input dates instead of the clock. Read files in a fixed order and
sort output rows on a unique key. Run the command twice from clean
inputs and compare the files. `cg.py repro` also scans `.ipynb` files.
A scan alone cannot establish that the notebook runs from a fresh start.

Each draw takes a seed, set once at the entry point of the script and recorded
in the work report. Seeding `random` or numpy does not seed polars:

```python
import numpy as np
import polars as pl

SEED = 20261204
pl.set_random_seed(SEED)           # polars draws; or seed=SEED on each call
rng = np.random.default_rng(SEED)  # numpy: pass rng to each function that draws
subsample = df.sample(n=100, seed=SEED)
```

scikit-learn takes `random_state=SEED`.

---

## Environment Setup with uv

```bash
# Initialize a new project
uv init project-name
cd project-name

# Add runtime dependencies
uv add polars numpy

# Add dev dependencies
uv add --dev pytest ruff memray

# For FastAPI projects
uv add fastapi "uvicorn[standard]" pydantic pydantic-settings httpx
uv add --dev pytest pytest-asyncio

# Sync environment (installs from uv.lock)
uv sync

# In checks and CI: --locked stops when uv.lock does not match pyproject.toml
uv sync --locked

# Run commands within the venv
uv run pytest
uv run ruff check .
uv run ruff format .
uv run python scripts/run_analysis.py

# Start FastAPI dev server
uv run uvicorn src.api_name.main:app --reload --port 8000
```

## .gitignore for Python Projects

```gitignore
# Python
__pycache__/
*.py[cod]
*.egg-info/
dist/
build/
.eggs/

# Virtual environments
.venv/
venv/
# DO NOT ignore uv.lock — commit it for reproducibility

# IDE
.vscode/
.idea/
*.swp

# OS
.DS_Store
Thumbs.db

# Testing & profiling
.pytest_cache/
.coverage
htmlcov/
*.prof
*.bin           # memray output

# Data (uncomment if large)
# data/

# Secrets — never commit
.env
*.env.local
*.pem
*.key
```

---

## Docstring Convention (Google Style)

Use Google-style docstrings consistently across the project.

```python
def compute_poverty_rate(
    df: pl.DataFrame,
    welfare_col: str,
    poverty_line: float,
    weight_col: str,
    minimum: int,
) -> float:
    """Compute the share of people whose welfare is below the poverty line.

    One row per person, and the weight counts people. On a file with one row
    per household, pass the household weight times the household size.

    Args:
        df: Survey data, one row per person.
        welfare_col: Welfare in <ppp_year> PPP dollars per person per day.
        poverty_line: <poverty_line>, per person per day, in <ppp_year> PPP
            dollars. No default: the user's plan names the line and its <ppp_year>.
        weight_col: Survey weight that counts people.
        minimum: Minimum number of rows in the plan for this survey round.

    Returns:
        Headcount poverty rate in [0, 1].

    Raises:
        ValueError: If welfare_col or weight_col is not in df, holds a null or
            a NaN, or poverty_line <= 0.
        InsufficientSampleError: If df has fewer rows than the plan requires.
    """
```
