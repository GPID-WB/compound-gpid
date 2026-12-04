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

## Testing polars DataFrames

```python
from polars.testing import assert_frame_equal


def test_transformation():
    input_df = pl.DataFrame({"x": [1, 2, 3]})
    expected = pl.DataFrame({"x": [1, 2, 3], "x_squared": [1, 4, 9]})

    result = add_squared_column(input_df)

    assert_frame_equal(result, expected)
```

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
    assert "share of the weight" in caplog.text
```

`caplog` does not see loguru; `python-technical`'s Logging and Errors says what to do in an application that uses loguru.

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

### Mocking external HTTP calls with `httpx.MockTransport`

```python
import httpx


def mock_handler(request: httpx.Request) -> httpx.Response:
    return httpx.Response(200, json={"ETH": 1.23})


def test_compute_with_mock_ppp():
    transport = httpx.MockTransport(mock_handler)
    client = httpx.Client(transport=transport)
    result = poverty_calc.compute_fgt(country="ETH", ppp_client=client)
    assert result["headcount_ratio"] >= 0
```

### Patching functions with `pytest-mock`

```python
def test_service_calls_db_once(mocker):
    mock_load = mocker.patch("myapp.services.load_from_database")
    mock_load.return_value = pl.DataFrame({"welfare": [1.0, 3.0], "weight": [1.0, 1.0]})

    result = compute_poverty_rate_for_country("ETH", 2022)

    mock_load.assert_called_once_with("ETH", 2022)
    assert 0 <= result <= 1
```
