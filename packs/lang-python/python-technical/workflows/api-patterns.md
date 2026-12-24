# API Patterns

Conventions for building REST APIs with FastAPI and pydantic. The GPID technical
team uses FastAPI for all HTTP services — data access APIs, model serving, and
internal tooling.

---

## 1. Project Structure for APIs

```
gpid-api/
├── src/
│   └── gpid_api/
│       ├── __init__.py
│       ├── main.py            # App factory, lifespan, middleware
│       ├── exceptions.py      # Service errors
│       ├── handlers.py        # Maps service errors to HTTP responses
│       ├── config.py          # Settings via pydantic-settings
│       ├── dependencies.py    # Shared FastAPI dependencies
│       ├── routers/
│       │   ├── __init__.py
│       │   ├── poverty.py     # /poverty endpoints
│       │   ├── inequality.py  # /inequality endpoints
│       │   └── health.py      # /health endpoint
│       ├── models/
│       │   ├── __init__.py
│       │   ├── requests.py    # Pydantic request models
│       │   └── responses.py   # Pydantic response models
│       └── services/
│           ├── __init__.py
│           └── poverty_calc.py  # Business logic, no FastAPI imports
├── tests/
│   ├── conftest.py
│   ├── test_poverty.py
│   └── test_inequality.py
├── pyproject.toml
└── README.md
```

**Key rule:** `services/` must never import from `fastapi`. Business logic is
tested independently of the HTTP layer.

---

## 2. Application Factory with Lifespan

```python
# src/gpid_api/main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from loguru import logger

from gpid_api.config import settings
from gpid_api.handlers import register_handlers
from gpid_api.routers import poverty, inequality, health


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle."""
    logger.info("Starting GPID API {}", settings.version)
    # Load reference data, warm caches, open DB connections
    app.state.ppp_factors = load_ppp_reference()
    yield
    # Cleanup on shutdown
    logger.info("Shutting down GPID API")


def create_app() -> FastAPI:
    app = FastAPI(
        title="GPID Data API",
        version=settings.version,
        lifespan=lifespan,
    )
    register_handlers(app)
    app.include_router(health.router)
    app.include_router(poverty.router, prefix="/poverty", tags=["poverty"])
    app.include_router(inequality.router, prefix="/inequality", tags=["inequality"])
    return app


app = create_app()
```

---

## 3. Pydantic Models — Request and Response

Never use raw dicts as request/response bodies. Every endpoint gets typed models.

```python
# src/gpid_api/models/requests.py
from pydantic import BaseModel, Field, field_validator
from typing import Annotated


class PovertyRequest(BaseModel):
    country: Annotated[str, Field(min_length=3, max_length=3, pattern="^[A-Z]{3}$")]
    year: Annotated[int, Field(ge=1990, le=2030)]
    # <poverty_line>: <ppp_year> PPP dollars per person per day; no default, the caller names it
    poverty_line: Annotated[float, Field(gt=0)]
    ppp_year: int  # <ppp_year>: the PPP vintage of poverty_line; no default, the caller names it
    welfare_type: str = "consumption"

    @field_validator("welfare_type")
    @classmethod
    def validate_welfare_type(cls, v: str) -> str:
        allowed = {"consumption", "income"}
        if v not in allowed:
            raise ValueError(f"welfare_type must be one of {allowed}")
        return v

    model_config = {"json_schema_extra": {"example": {
        "country": "ETH",
        "year": 2022,
        # <poverty_line>: <ppp_year> PPP dollars per person per day
        "poverty_line": <poverty_line>,
        "ppp_year": <ppp_year>,
        "welfare_type": "consumption",
    }}}
```

```python
# src/gpid_api/models/responses.py
from pydantic import BaseModel


class PovertyEstimate(BaseModel):
    country: str
    year: int
    poverty_line: float
    headcount_ratio: float
    poverty_gap: float
    severity: float
    n_observations: int
    welfare_unit: str  # "<ppp_year> PPP dollars per person per day", from the line used; no default
    notes: str | None = None


class PovertyResponse(BaseModel):
    status: str = "ok"
    data: PovertyEstimate
    request_id: str
```

For cross-field validation (e.g., `start_year <= end_year`), use `@model_validator`:

```python
from pydantic import BaseModel, Field, model_validator
from typing import Annotated, Self


class YearRangeRequest(BaseModel):
    start_year: Annotated[int, Field(ge=1990, le=2030)]
    end_year:   Annotated[int, Field(ge=1990, le=2030)]
    country:    Annotated[str, Field(min_length=3, max_length=3)]

    @model_validator(mode="after")
    def check_year_range(self) -> Self:
        if self.start_year > self.end_year:
            raise ValueError(
                f"start_year ({self.start_year}) must be <= end_year ({self.end_year})"
            )
        return self
```

---

## 4. Router Organization

```python
# src/gpid_api/routers/poverty.py
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from loguru import logger

from gpid_api.dependencies import get_ppp_data, require_api_key
from gpid_api.models.requests import PovertyRequest
from gpid_api.models.responses import PovertyResponse
from gpid_api.services import poverty_calc

router = APIRouter()


@router.post(
    "/estimate",
    response_model=PovertyResponse,
    status_code=status.HTTP_200_OK,
    summary="Compute FGT poverty estimates",
)
def estimate_poverty(
    request: PovertyRequest,
    ppp_data: dict = Depends(get_ppp_data),
    _: None = Depends(require_api_key),   # auth dependency
) -> PovertyResponse:
    """Compute headcount ratio, poverty gap, and severity for a country-year."""
    logger.info("Poverty estimate request: country={} year={}", request.country, request.year)
    # A line in one PPP vintage on welfare converted with another gives a wrong headcount with no error.
    if request.ppp_year != ppp_data["ppp_year"]:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"poverty_line is in {request.ppp_year} PPP dollars; the loaded PPP factors are {ppp_data['ppp_year']}",
        )

    # Let domain exceptions propagate to app-level exception handlers (see §8)
    result = poverty_calc.compute_fgt(
        country=request.country,
        year=request.year,
        poverty_line=request.poverty_line,
        ppp_data=ppp_data,
    )

    return PovertyResponse(data=result, request_id=str(uuid4()))


@router.get("/countries", summary="List available countries")
def list_countries() -> list[str]:
    return poverty_calc.available_countries()
```

---

## 5. Dependency Injection

```python
# src/gpid_api/dependencies.py
import secrets

from fastapi import HTTPException, Request, Security, status
from fastapi.security import APIKeyHeader

from gpid_api.config import settings

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def require_api_key(supplied: str | None = Security(api_key_header)) -> None:
    expected = settings.api_token.get_secret_value()
    if supplied is None or not secrets.compare_digest(supplied, expected):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid or missing API key",
        )


async def get_ppp_data(request: Request) -> dict:
    """Load PPP reference data from app state (loaded at startup), with its vintage under "ppp_year"."""
    return request.app.state.ppp_factors
```

---

## 6. Configuration with pydantic-settings

```python
# src/gpid_api/config.py
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    version: str = "0.1.0"
    api_token: SecretStr            # from API_TOKEN; no default; hidden in logs and reprs
    upstream_url: str               # from UPSTREAM_URL: the data API the endpoints call
    data_path: str = "data/"
    log_level: str = "INFO"
    max_page_size: int = 1000


settings = Settings()   # instantiated once at module import
```

```bash
# .env: read by Settings, never committed; commit a .env.example with the names and no values
API_TOKEN=
UPSTREAM_URL=
DATA_PATH=/mnt/gpid/data
LOG_LEVEL=DEBUG
```

Addresses and credentials live in the environment, never in code: the code reads `settings`,
which reads the environment and `.env`.

---

## 7. Async Patterns

FastAPI runs a plain `def` endpoint in a thread pool, a set of workers
that can wait for a file or database without holding up the event loop.
The loop schedules other requests while an `async def` endpoint awaits
a result. Calling a blocking function directly inside `async def` stops
that loop. Ordinary helper calls do not move to a worker automatically.
Use `def` for a blocking service as in section 4. Use `async def` with
awaitable calls. See FastAPI's [Concurrency and async / await](https://fastapi.tiangolo.com/async/).

httpx follows no redirect by default, and `raise_for_status()` raises on a
redirect, a 4xx or a 5xx (measured, httpx 0.28.1). Call it on every response
before reading its body; give the client `follow_redirects=True` only when the
upstream API redirects.

```python
import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from fastapi import APIRouter, FastAPI, Request
from fastapi.concurrency import run_in_threadpool

from gpid_api.config import settings


# Create the shared HTTP client once in lifespan — never once per request.
# The address comes from settings (UPSTREAM_URL), so the code holds none.
@asynccontextmanager
async def lifespan(app: FastAPI):
    async with httpx.AsyncClient(base_url=settings.upstream_url, timeout=10.0) as client:
        app.state.http_client = client
        yield


router = APIRouter()


# File reads can wait in a worker. This route counts text records.
@router.get("/records")
def count_records():
    return {"lines": len(Path("records.txt").read_text(encoding="utf-8").splitlines())}


# The shared client lets this endpoint yield while waiting.
@router.get("/data")
async def get_data(request: Request):
    client: httpx.AsyncClient = request.app.state.http_client
    response = await client.get("/data")
    response.raise_for_status()   # an error page is never read as data
    return response.json()


# Concurrent external calls — fetch multiple things in parallel
@router.get("/combined")
async def get_combined(country: str, year: int, request: Request):
    client: httpx.AsyncClient = request.app.state.http_client
    query = {"country": country, "year": year}

    poverty_resp, inequality_resp = await asyncio.gather(
        client.get("/poverty", params=query),
        client.get("/inequality", params=query),
    )
    poverty_resp.raise_for_status()
    inequality_resp.raise_for_status()

    return {
        "poverty":    poverty_resp.json(),
        "inequality": inequality_resp.json(),
    }


# An async endpoint can also send a blocking step to a worker explicitly.
@router.get("/read")
async def read_file():
    data = await run_in_threadpool(Path("records.txt").read_text, encoding="utf-8")
    return {"lines": len(data.splitlines())}
```

For sustained CPU work in pure Python consider a separate process or a
task queue. A worker thread alone does not guarantee parallel execution.
Include the router when creating the app. When combining with section 2,
manage both resources in one lifespan.

---

## 8. Error Handling

Define a custom exception hierarchy in `exceptions.py`. Never raise bare
`HTTPException` from service layer code — that couples business logic to HTTP.

The canonical hierarchy is defined in `AppError` — see
[Logging and Errors](logging-and-errors.md#2-custom-exceptions) for the full
exception class definitions. Put those classes in `gpid_api.exceptions`.
Call `register_handlers(app)` inside `create_app()` as in section 2.
Each app needs its own mappings. Decorating only the app created when
the file loads leaves a new test app without the mapping for a missing survey.

```python
# src/gpid_api/handlers.py
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from gpid_api.exceptions import DataNotFoundError, DataQualityError, InsufficientSampleError


def register_handlers(app: FastAPI) -> None:
    """Map service errors on this instance of the app."""
    @app.exception_handler(DataNotFoundError)
    async def data_not_found_handler(request: Request, exc: DataNotFoundError):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(DataQualityError)
    async def data_quality_handler(request: Request, exc: DataQualityError):
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(InsufficientSampleError)
    async def insufficient_sample_handler(request: Request, exc: InsufficientSampleError):
        return JSONResponse(status_code=422, content={"detail": str(exc)})
```

---

## 9. Testing FastAPI Endpoints

Use a test app with made-up factors and a test data source. Here the
service reads one row per person with `load_survey(country, year)` in
the requested units. Replace the reader in the service, leaving its
weight checks and headcount calculation in place. Adapt that name to
the project. The unknown country must be absent from the test source.

```python
# tests/conftest.py
import pytest
from fastapi.testclient import TestClient

from gpid_api.config import settings
from gpid_api.main import create_app

@pytest.fixture(scope="session")
def client():
    app = create_app()
    with TestClient(app) as c:
        yield c

@pytest.fixture
def auth_headers():
    # the token the app reads from the environment (API_TOKEN), never one typed here
    return {"X-API-Key": settings.api_token.get_secret_value()}
```

```python
# tests/test_poverty.py
import pytest
from fastapi import status
import polars as pl
from gpid_api.services import poverty_calc

# made-up line 40, in the welfare's own units (in real code <poverty_line> in <ppp_year> PPP dollars per person per day);
# a person exactly at the line is not poor (poor means strictly below). The first test also checks the estimate.
LINE = 40


@pytest.fixture
def body(client):
    """A valid request, in the PPP vintage of the factors the app loaded."""
    request = {"country": "ETH", "year": 2022, "poverty_line": LINE}
    return request | {"ppp_year": client.app.state.ppp_factors["ppp_year"]}


def test_poverty_estimate_succeeds(client, auth_headers, body, monkeypatch):
    # One row per person. Welfare is already in the units of the made-up line.
    survey = pl.DataFrame({"welfare": [12.0, 30.0, 55.0, 80.0], "weight": [1.0, 2.0, 1.0, 1.0]})
    monkeypatch.setattr(poverty_calc, "load_survey", lambda country, year: survey)
    response = client.post("/poverty/estimate", json=body, headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()["data"]
    # The first two people weigh 1 + 2 out of 5.
    assert data["headcount_ratio"] == pytest.approx(3 / 5)


def test_unknown_country_returns_404(client, auth_headers, body):
    response = client.post("/poverty/estimate", json=body | {"country": "ZZZ"}, headers=auth_headers)
    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_other_ppp_vintage_rejected(client, auth_headers, body):
    response = client.post("/poverty/estimate", json=body | {"ppp_year": body["ppp_year"] + 1}, headers=auth_headers)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_missing_api_key_returns_403(client, body):
    response = client.post("/poverty/estimate", json=body)
    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_invalid_year_rejected(client, auth_headers, body):
    response = client.post("/poverty/estimate", json=body | {"year": 1800}, headers=auth_headers)  # before the valid range
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
```
