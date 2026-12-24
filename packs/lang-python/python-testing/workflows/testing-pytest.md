# Testing with pytest

## Layout

```
project/
├── src/
│   └── project_name/
│       ├── __init__.py
│       └── module.py
├── tests/
│   ├── conftest.py           # shared fixtures
│   ├── test_module.py
│   └── fixtures/
│       └── sample_data.csv   # small made-up data
└── pyproject.toml
```

In `pyproject.toml`:
```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-v --tb=short"
```

## Test Structure

```python
def test_function_does_expected_thing():
    """Test that function produces expected output for normal input."""
    # Arrange
    input_df = pl.DataFrame({"id": [1, 2, 3], "value": [10, 20, 30]})

    # Act
    result = my_function(input_df)

    # Assert
    assert result.shape == (3, 3)
    assert result["computed"].to_list() == [100, 200, 300]
```

## Fixtures

```python
import pytest
import polars as pl


@pytest.fixture
def sample_data():
    """Minimal sample data: one row per person, and a weight that counts people."""
    return pl.DataFrame({
        "id": [1, 2, 3],
        "income": [1000.0, 2000.0, 3000.0],
        "weight": [1.0, 1.0, 3.0],
        "region": ["SSA", "EAP", "SSA"],
    })


@pytest.fixture
def empty_data():
    """Create empty DataFrame with expected schema."""
    return pl.DataFrame(
        schema={"id": pl.Int64, "income": pl.Float64, "weight": pl.Float64, "region": pl.String}
    )


def test_aggregation(sample_data):
    result = aggregate_by_region(sample_data)
    # the weighted mean of SSA, worked out from its two rows: unequal weights, so not the plain mean
    # kept a formula from the fixture: check_worked_values computes FGT measures only, not a mean
    expected = (1000.0 * 1.0 + 3000.0 * 3.0) / (1.0 + 3.0)
    assert result.filter(pl.col("region") == "SSA")["mean_income"][0] == pytest.approx(expected)
```

## Parametrize

```python
@pytest.mark.parametrize("input_val, expected", [
    (0, "low"),
    (50000, "medium"),
    (100000, "high"),
    (-1, "invalid"),
])
def test_categorize_income(input_val, expected):
    result = categorize_income(input_val)
    assert result == expected
```

## Temporary Files

```python
def test_write_output(tmp_path):
    output_file = tmp_path / "output.csv"

    write_results(data, output_file)

    assert output_file.exists()
    result = pl.read_csv(output_file)
    assert result.shape[0] == expected_rows
```

## Before restructuring an analysis

Save the current outputs, inputs and package versions. Run the new code
on the same inputs. Compare keys, row counts, weights and estimates in
a fixed order. Investigate differences before replacing the saved files.
Matching old code can repeat an old error. Check an independent answer
too, such as a hand calculation, Stata or R, or a published PIP figure
for the same population, release, weights, units and line.

## Testing polars DataFrames

```python
from polars.testing import assert_frame_equal


def test_transformation():
    input_df = pl.DataFrame({"x": [1, 2, 3]})
    expected = pl.DataFrame({"x": [1, 2, 3], "x_squared": [1, 4, 9]})

    result = add_squared_column(input_df)

    assert_frame_equal(result, expected)


def test_weighted_mean(sample_data):
    # One row per person. The two SSA incomes have weights 1 and 3.
    result = aggregate_by_region(sample_data).sort("region")
    expected = pl.DataFrame({"region": ["EAP", "SSA"], "mean_income": [2000.0, 2500.0]})
    assert_frame_equal(result.select("region", "mean_income"), expected, rel_tol=1e-10, abs_tol=1e-12)
```

The tolerances here allow numerical noise in this test. Pick tolerances
from the precision needed in the output. A relative tolerance scales with
the expected value. An absolute tolerance matters near zero. Use `rel=`
and `abs=` with `pytest.approx`. For polars 2.2 use `rel_tol=` and
`abs_tol=`. The pandas equivalents are `rtol=` and `atol=`.
Check keys, counts and categories exactly.

When the order of the rows is not part of the result, such as after a `group_by` without `maintain_order=True`, compare with `assert_frame_equal(result, expected, check_row_order=False)`, or sort both on their keys first.

## Testing an Estimate

Compare the estimate with a worked example: a small made-up frame, and its value worked out step by step in the test. Compare floats with `pytest.approx`, never with `==`.

```python
def test_headcount_matches_the_worked_example():
    # one row per person; made-up line 40, strictly inside the welfare values, in the welfare's own units
    # (in real code <poverty_line> in <ppp_year> PPP dollars per person per day);
    # a person exactly at the line is not poor (poor means strictly below)
    poverty_line = 40
    df = pl.DataFrame({"welfare": [12.0, 30.0, 55.0, 80.0], "weight": [1.0, 2.0, 1.0, 1.0]})
    # worked example: the people below the line weigh 1 + 2 = 3 of 5
    assert headcount(df, "welfare", "weight", poverty_line) == pytest.approx(0.6)
```

## Testing Errors

Bad input must stop the code with an error. The test expects that error; it never expects the bad rows to disappear without a word.

```python
# made-up line 40, in the welfare's own units (in real code <poverty_line> in <ppp_year> PPP dollars per person per day);
# a person exactly at the line is not poor (poor means strictly below). These tests expect an error, not an estimate.
LINE = 40


def test_invalid_input_raises():
    with pytest.raises(ValueError, match="must be a DataFrame"):
        my_function("not a dataframe")


def test_missing_weight_raises():
    df = pl.DataFrame({"welfare": [12.0, 55.0], "weight": [1.0, None]})
    with pytest.raises(ValueError, match="weight"):
        headcount(df, "welfare", "weight", poverty_line=LINE)


def test_nan_welfare_raises():
    df = pl.DataFrame({"welfare": [12.0, float("nan")], "weight": [1.0, 1.0]})
    with pytest.raises(ValueError, match="welfare"):
        headcount(df, "welfare", "weight", poverty_line=LINE)


def test_duplicate_household_ids_raise():
    df = pl.DataFrame({"hhid": [1, 1, 2], "welfare": [10.0, 20.0, 30.0]})
    with pytest.raises(ValueError, match="duplicate"):
        merge_rosters(df, roster)
```

## Edge Cases to Always Test

```python
def test_empty_dataframe(empty_data):
    result = my_function(empty_data)
    assert result.shape[0] == 0


def test_single_row():
    df = pl.DataFrame({"id": [1], "value": [42.0]})
    result = my_function(df)
    assert result.shape[0] == 1
```

## Checking a Logged Warning

pytest captures the standard `logging` module by itself and shows its messages when a test fails, so tests need no setup to silence logs. The `caplog` fixture checks that a warning was logged, such as the warning of a drop rule that the user's plan names:

```python
import logging


def test_drop_rule_warns_with_the_share(caplog):
    df = pl.DataFrame({"welfare": [12.0, None, 55.0], "weight": [1.0, 1.0, 2.0]})
    with caplog.at_level(logging.WARNING):
        apply_drop_rule(df)
    # One row per person. The one dropped row represents 1/4 of the weight.
    assert any(r.levelno == logging.WARNING and
               r.getMessage() == "dropping 1 row, share of the weight 0.2500"
               for r in caplog.records)
```

`caplog` does not see loguru by default. In a test fixture, add
`caplog.handler` with `sink = logger.add(caplog.handler, format="{message}")`.
Remove that sink in a `finally` block with `logger.remove(sink)`.
See the [loguru pytest example](https://loguru.readthedocs.io/en/stable/resources/migration.html#replacing-caplog-fixture-from-pytest-library).

## Running Tests

```bash
uv run pytest                         # all tests
uv run pytest tests/test_module.py    # one file
uv run pytest -k "test_aggregation"   # by name pattern
uv run pytest -v --tb=long            # full tracebacks
uv run pytest --cov=src --cov-report=html   # with a coverage report (pytest-cov)
```

---

## API Tests

The tests of a FastAPI app, with the `client` fixture over `TestClient`, the key header and the status codes, are in `python-technical`, API Patterns, section "Testing FastAPI Endpoints"; they are not repeated here. `TestClient` also calls `async def` endpoints. A test that must itself `await` uses `httpx.AsyncClient(transport=httpx.ASGITransport(app=app))`, with `pytest-asyncio` as a dev dependency (see Project Setup in `python-technical`) and `asyncio_mode = "auto"` under `[tool.pytest.ini_options]`.

---

## Mocking Dependencies

### Replace only the source of the rows

The service takes one row per person in the units of the test line.
Keep the real headcount calculation in both tests. Use the project's
`headcount` function that calls `stop_on_missing` as above. The first
test uses httpx's in-memory transport. The second replaces the database
reader where the service looks it up, with pytest's `monkeypatch`.

```python
import httpx


def test_http_headcount():
    # Made-up line in the units of welfare. One row per person.
    line = 40
    rows = {"welfare": [12.0, 30.0, 55.0, 80.0], "weight": [1.0, 2.0, 1.0, 1.0]}
    transport = httpx.MockTransport(lambda request: httpx.Response(200, json=rows))
    with httpx.Client(transport=transport) as client:
        response = client.get(test_url)
        response.raise_for_status()
        df = pl.DataFrame(response.json())
    # The two people below the line weigh 1 + 2 out of 5.
    assert headcount(df, "welfare", "weight", line) == pytest.approx(3 / 5)


def test_database_headcount(monkeypatch):
    # One row per person. The same made-up line and weights, with the rows reversed.
    line = 40
    data = pl.DataFrame({"welfare": [80.0, 55.0, 30.0, 12.0], "weight": [1.0, 1.0, 2.0, 1.0]})
    monkeypatch.setattr(service, "load_from_database", lambda country, year: data)
    assert service.compute_poverty_rate_for_country("ETH", 2022, line) == pytest.approx(3 / 5)
```

## Test the input check before estimation

One row per person. Run these cases with the project's `stop_on_missing`.
For its pandas form use `pd.DataFrame` in place of `pl.DataFrame`.
A text PSU code is a valid identifier. A text weight or welfare is unsafe
even when the text looks like a number.

```python
def test_text_psu():
    df = pl.DataFrame({"welfare": [1, 2], "weight": [2, 1], "x": [0, 1], "psu": ["A", "B"]})
    stop_on_missing(df, ["welfare", "weight", "x", "psu"])


@pytest.mark.parametrize("name", ["welfare", "weight", "x"])
def test_infinite_input(name):
    df = pl.DataFrame({name: [1.0, float("inf")]})
    with pytest.raises(ValueError, match="infinite"):
        stop_on_missing(df, [name])


@pytest.mark.parametrize("name", ["welfare", "weight"])
def test_text_measure(name):
    df = pl.DataFrame({name: ["a", "b"]})
    with pytest.raises(ValueError, match="numeric"):
        stop_on_missing(df, [name])
```
