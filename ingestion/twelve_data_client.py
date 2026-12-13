"""Client for the Twelve Data time_series API."""

import os
from datetime import date

import requests
from dotenv import load_dotenv

BASE_URL = "https://api.twelvedata.com/time_series"


class TwelveDataError(Exception):
    """Raised when a Twelve Data request fails or returns an error."""


def get_api_key() -> str:
    load_dotenv()
    api_key = os.getenv("TWELVE_DATA_API_KEY")
    if not api_key:
        raise TwelveDataError("TWELVE_DATA_API_KEY not found. Check your .env file.")
    return api_key


def fetch_daily_prices(
    symbol: str,
    outputsize: int | None = 5,
    start_date: date | None = None,
) -> list[dict]:
    """Return raw daily OHLCV rows for one symbol, newest first."""
    params = {
        "symbol": symbol,
        "interval": "1day",
        "apikey": get_api_key(),
    }
    if outputsize is not None:
        params["outputsize"] = outputsize
    if start_date is not None:
        params["start_date"] = start_date.isoformat()

    try:
        response = requests.get(BASE_URL, params=params, timeout=30)
    except requests.RequestException as exc:
        # Report only the error type: the full message would contain the URL, and the URL contains the API key.
        raise TwelveDataError(
            f"Request for {symbol} failed: {type(exc).__name__}"
        ) from None

    if response.status_code != 200:
        raise TwelveDataError(
            f"Request for {symbol} returned HTTP {response.status_code}"
        )

    payload = response.json()

    if payload.get("status") != "ok":
        raise TwelveDataError(
            f"API error for {symbol}: {payload.get('message', 'unknown error')}"
        )

    values = payload.get("values")
    if not isinstance(values, list) or not values:
        raise TwelveDataError(f"No price data returned for {symbol}")

    return values


if __name__ == "__main__":
    rows = fetch_daily_prices("AAPL", outputsize=5)
    print(f"Fetched {len(rows)} rows. Newest row:")
    print(rows[0])