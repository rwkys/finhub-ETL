"""Fetch and transform daily prices for several tickers."""

import logging
import time
from collections.abc import Mapping
from datetime import date

from ingestion.config import REQUEST_DELAY_SECONDS, TICKERS
from ingestion.transform import StockPrice, TransformError, transform_rows
from ingestion.twelve_data_client import TwelveDataError, fetch_daily_prices

logger = logging.getLogger(__name__)


def extract_all(
    symbols: list[str] = TICKERS,
    outputsize: int | None = 5,
    start_date: date | Mapping[str, date] | None = None,
) -> tuple[list[StockPrice], dict[str, str]]:
    """Return (records, failures). One failing ticker doesn't stop the others.

    start_date may be a single date for every ticker, or a dict of
    {symbol: date} to give each ticker its own start.
    """
    records: list[StockPrice] = []
    failures: dict[str, str] = {}

    for index, symbol in enumerate(symbols):
        if index > 0:
            time.sleep(REQUEST_DELAY_SECONDS)

        if isinstance(start_date, Mapping):
            symbol_start = start_date.get(symbol)
        else:
            symbol_start = start_date

        logger.info("Fetching %s", symbol)
        try:
            raw_rows = fetch_daily_prices(
                symbol, outputsize=outputsize, start_date=symbol_start
            )
            records.extend(transform_rows(symbol, raw_rows))
        except (TwelveDataError, TransformError) as exc:
            logger.error("Failed for %s: %s", symbol, exc)
            failures[symbol] = str(exc)

    return records, failures


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s"
    )
    all_records, all_failures = extract_all()

    print(f"\n{len(all_records)} records from {len(TICKERS)} tickers")
    for symbol in TICKERS:
        count = sum(1 for record in all_records if record.symbol == symbol)
        print(f"  {symbol}: {count} rows")

    if all_failures:
        print("\nFailures:")
        for symbol, message in all_failures.items():
            print(f"  {symbol}: {message}")