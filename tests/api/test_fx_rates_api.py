import time
import pytest
import requests
from jsonschema import validate

BASE_URL = "https://api.frankfurter.dev/v1"
TIMEOUT_SECONDS = 10

LATEST_RATES_SCHEMA = {
    "type": "object",
    "required": ["amount", "base", "date", "rates"],
    "properties": {
        "amount": {"type": "number", "exclusiveMinimum": 0},
        "base": {"type": "string", "minLength": 3, "maxLength": 3},
        "date": {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"},
        "rates": {
            "type": "object",
            "required": ["AUD", "USD", "EUR", "GBP"],
            "additionalProperties": {"type": "number", "exclusiveMinimum": 0},
        },
    },
    "additionalProperties": False,
}


@pytest.mark.api
@pytest.mark.smoke
def test_latest_nzd_rates_schema() -> None:
    """TC-API-01 (REQ-API-01): Latest NZD FX rates conform strictly to JSON Schema."""
    resp = requests.get(
        f"{BASE_URL}/latest",
        params={"base": "NZD", "symbols": "AUD,USD,EUR,GBP"},
        timeout=TIMEOUT_SECONDS,
    )
    assert resp.status_code == 200
    payload = resp.json()

    validate(instance=payload, schema=LATEST_RATES_SCHEMA)
    assert payload["base"] == "NZD"
    assert payload["amount"] == 1.0


@pytest.mark.api
def test_supported_currencies_include_major_pairs() -> None:
    """TC-API-02 (REQ-API-02): Currencies catalogue exposes major NZ & global pairs."""
    resp = requests.get(f"{BASE_URL}/currencies", timeout=TIMEOUT_SECONDS)
    assert resp.status_code == 200
    currencies = resp.json()

    for code in ("NZD", "AUD", "USD", "EUR", "GBP"):
        assert code in currencies, f"Missing expected currency code: {code}"
        assert isinstance(currencies[code], str) and currencies[code].strip() != ""


@pytest.mark.api
def test_nzd_conversion_amount_linearity() -> None:
    """TC-API-03 (REQ-API-03): FX conversion scales linearly for amount=100 vs amount=1."""
    r1 = requests.get(
        f"{BASE_URL}/latest",
        params={"base": "NZD", "symbols": "USD", "amount": 1},
        timeout=TIMEOUT_SECONDS,
    )
    r100 = requests.get(
        f"{BASE_URL}/latest",
        params={"base": "NZD", "symbols": "USD", "amount": 100},
        timeout=TIMEOUT_SECONDS,
    )
    assert r1.status_code == 200 and r100.status_code == 200

    unit_rate = r1.json()["rates"]["USD"]
    converted_100 = r100.json()["rates"]["USD"]
    assert converted_100 == pytest.approx(unit_rate * 100, abs=0.05)


@pytest.mark.api
def test_historical_fx_rate_lookup() -> None:
    """TC-API-04 (REQ-API-04): Historical business-day FX lookup returns deterministic data."""
    target_date = "2025-01-15"
    resp = requests.get(
        f"{BASE_URL}/{target_date}",
        params={"base": "NZD", "symbols": "USD,AUD"},
        timeout=TIMEOUT_SECONDS,
    )
    assert resp.status_code == 200
    payload = resp.json()

    assert payload["date"] == target_date
    assert payload["base"] == "NZD"
    assert payload["rates"]["USD"] > 0
    assert payload["rates"]["AUD"] > 0


@pytest.mark.api
@pytest.mark.negative
def test_invalid_base_currency_returns_404() -> None:
    """TC-API-05 (REQ-API-05): Invalid currency code returns clean HTTP 404 (not 5xx)."""
    resp = requests.get(
        f"{BASE_URL}/latest",
        params={"base": "XYZ"},
        timeout=TIMEOUT_SECONDS,
    )
    assert resp.status_code == 404


@pytest.mark.api
@pytest.mark.negative
def test_malformed_date_returns_client_error() -> None:
    """TC-API-06 (REQ-API-05): Malformed date path returns HTTP 4xx (never 200 or 5xx)."""
    resp = requests.get(
        f"{BASE_URL}/2025-99-99",
        params={"base": "NZD"},
        timeout=TIMEOUT_SECONDS,
    )
    assert 400 <= resp.status_code < 500, f"Expected 4xx client error, got {resp.status_code}"


@pytest.mark.api
@pytest.mark.smoke
def test_fx_api_response_time_sla() -> None:
    """TC-API-07 (REQ-API-06): Latest FX endpoint meets < 3.0s SLA."""
    start = time.perf_counter()
    resp = requests.get(
        f"{BASE_URL}/latest",
        params={"base": "NZD", "symbols": "USD"},
        timeout=TIMEOUT_SECONDS,
    )
    elapsed = time.perf_counter() - start

    assert resp.status_code == 200
    assert elapsed < 3.0, f"API latency exceeded 3.0s SLA: {elapsed:.2f}s"
