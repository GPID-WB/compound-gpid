# Logging and Error Handling

Logging, custom exceptions, input checks and profiling. The rule, from `python-shared`:

- A package or a script uses the standard `logging` module.
- loguru is allowed in an application, such as an API or a command-line tool, when the team picks it.
- `print()` only for a command-line tool's output. Never print or log data rows: log counts and shares.
- Never a bare `except:`, an `except` that passes, or an `except Exception` that returns `None`: each hides the error.

---

## 1. Logging

### The standard `logging` module, in packages and scripts

Each module takes its own logger. A package configures nothing: the code that runs it decides where messages go (the Python logging HOWTO, "Configuring Logging for a Library").

```python
import logging

logger = logging.getLogger(__name__)
```

A script configures logging once, in its entry point:

```python
import logging

logger = logging.getLogger(__name__)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    logger.info("run started")


if __name__ == "__main__":
    main()
```

Put the values in the message with `%`-style fields and pass them as arguments. Not an f-string: an f-string is built even when the level is off, and log tools can no longer group the messages that share a template (ruff rule G004).

```python
logger.debug("reading %s", path)
logger.info("survey %s %d: %d rows", country, year, df.height)
logger.warning("sample of %d rows, below the minimum of %d", n_obs, minimum)

try:
    result = compute_poverty_index(df, poverty_line)
except DataQualityError:
    logger.exception("poverty index failed for %s %d", country, year)  # logs the traceback too
    raise
```

### loguru, in an application

loguru builds its message with `str.format`, so its fields are `{}`. A value passed by keyword after the message, such as `n=5`, goes to the record's `extra`, and a format without `{extra}` never shows it (measured, loguru 0.7.3). So put each value in the message.

```python
import sys

from loguru import logger


def configure_logging(level: str = "INFO") -> None:
    """Call once, when the application starts (for an API, in its lifespan)."""
    logger.remove()  # the default handler
    logger.add(sys.stderr, level=level, format="{level: <8} | {name}:{line} | {message}")


logger.info("survey {} {}: {} rows", country, year, df.height)
```

Before an application mixes loguru with packages that use `logging`:

- loguru does not receive the messages of the standard `logging` module by itself (measured, loguru 0.7.3). Its README gives an `InterceptHandler` class that forwards them.
- pytest's `caplog` sees only the standard `logging` module. loguru's documentation gives a fixture that sends loguru's messages to `caplog`.

---

## 2. Custom Exceptions

A typed set of exceptions lets a caller catch one kind of error, and lets an API map each kind to an HTTP status.

```python
# src/your_package/exceptions.py


class AppError(Exception):
    """Base class of the application's errors. Never raised itself."""


class DataNotFoundError(AppError):
    """The requested data are not in the reference database."""

    def __init__(self, entity: str, identifier: str) -> None:
        self.entity = entity
        self.identifier = identifier
        super().__init__(f"{entity} not found: {identifier!r}")


class DataQualityError(AppError):
    """The data fail a check that the computation needs."""

    def __init__(self, message: str, n_failing: int | None = None) -> None:
        self.n_failing = n_failing
        detail = f" ({n_failing} failing rows)" if n_failing else ""
        super().__init__(f"Data quality check failed: {message}{detail}")


class InsufficientSampleError(AppError):
    """The sample is too small for a reliable estimate."""

    def __init__(self, n: int, minimum: int) -> None:
        self.n = n
        self.minimum = minimum
        super().__init__(f"Insufficient sample: {n} observations (minimum: {minimum})")
```

---

## 3. Catching Exceptions

Catch by name the exceptions you can handle; let the others propagate, or raise a new one that names what failed, with `from` so that the first traceback stays.

```python
# <poverty_line>: <ppp_year> PPP dollars per person per day, the unit of welfare
poverty_line = <poverty_line>

try:
    result = compute_poverty_index(df, poverty_line)
except InsufficientSampleError as e:
    logger.warning("no estimate for %s: %d observations, minimum %d", country, e.n, e.minimum)
    result = None
except DataNotFoundError:
    raise  # the caller decides
except ValueError as e:
    raise RuntimeError(f"poverty computation failed for {country}") from e
```

The message of an exception says what was found and what was expected. Clean up with `with` blocks or `try ... finally`.

---

## 4. Checking Inputs

Check at the boundary, at the top of the function, and stop with a clear message. The check of missing values is `python-shared`'s `stop_on_missing`, which sees both null and NaN. Where the user's own plan names a rule to drop rows, `python-shared` shows the warning with their count and their share of the weight.

```python
import logging

import polars as pl

logger = logging.getLogger(__name__)


def compute_poverty_rate(
    df: pl.DataFrame,
    poverty_line: float,
    minimum: int,
    welfare_col: str = "welfare",
    weight_col: str = "weight",
    size_col: str = "hh_size",
) -> float:
    """Share of people whose welfare is below the poverty line.

    One row per household. The weight is the household weight; each household counts its
    weight times its size, so the rate is a share of people, not of households.

    Args:
        df: One row per household: welfare per person, weight and household size.
        minimum: Minimum number of households from the plan for this survey round.
        poverty_line: In the unit of welfare, such as <ppp_year> PPP dollars per person per day.

    Raises:
        ValueError: A column is absent, holds a null, a NaN or an infinite value, a welfare or a weight
            is not numeric, a welfare is negative, a weight is not positive, or poverty_line <= 0.
        InsufficientSampleError: Fewer households than the plan requires.
        DataQualityError: A household size that is not positive.
    """
    absent = [c for c in (welfare_col, weight_col, size_col) if c not in df.columns]
    if absent:
        raise ValueError(f"missing columns: {absent}; the frame has {df.columns}")
    if poverty_line <= 0:
        raise ValueError(f"poverty_line must be positive, got {poverty_line}")
    if minimum < 1:
        raise ValueError("a minimum sample must include at least one household")
    if df.height < minimum:
        raise InsufficientSampleError(n=df.height, minimum=minimum)
    stop_on_missing(df, [welfare_col, weight_col, size_col], welfare=welfare_col, weight=weight_col)
    n_bad = df.filter(pl.col(size_col) <= 0).height
    if n_bad:
        raise DataQualityError(f"{size_col!r} is not positive", n_failing=n_bad)

    person_weight = pl.col(weight_col) * pl.col(size_col)
    rate = df.select(
        person_weight.filter(pl.col(welfare_col) < poverty_line).sum() / person_weight.sum()
    ).item()
    logger.debug("headcount computed on %d households", df.height)
    return rate
```

---

## 5. Profiling

Measure before you change code for speed. The tools are dev dependencies; `<entry>` is the script that runs the work.

```bash
uv add --dev snakeviz memray line_profiler
uv run python -m cProfile -o profile.prof <entry>.py    # time by function
uv run snakeviz profile.prof
uv run python -m memray run -o memory.bin <entry>.py    # memory
uv run python -m memray flamegraph memory.bin
uv run kernprof -l -v <entry>.py                         # time by line, for functions marked @profile
```

For a quick check inside the code, a decorator logs how long a function takes:

```python
import functools
import logging
import time
from pathlib import Path

import polars as pl

logger = logging.getLogger(__name__)


def timed(fn):
    """Log how long each call of fn takes."""

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = fn(*args, **kwargs)
        logger.debug("%s took %.1f ms", fn.__name__, (time.perf_counter() - start) * 1000)
        return result

    return wrapper


@timed
def read_survey(path: Path) -> pl.DataFrame:
    return pl.read_parquet(path)
```
