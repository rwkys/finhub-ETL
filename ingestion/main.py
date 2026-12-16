"""Pipeline entry point: backfill or incrementally update daily prices."""

import argparse
import logging
import sys
from datetime import date, timedelta

from ingestion.config import TICKERS
from ingestion.extract import extract_all
from ingestion.load import get_latest_trade_dates, load_prices

logger = logging.getLogger(__name__)

BACKFILL_DAYS = 730  # about two years
LOOKBACK_DAYS = 3  # re-fetch recent days to overwrite partial or revised rows


def run(start_date: date | dict[str, date]) -> int:
    """Extract from start_date, load, and return a process exit code."""
    records, failures = extract_all(outputsize=None, start_date=start_date)
    load_prices(records)

    if failures:
        logger.error("Run finished with failures: %s", list(failures))
        return 1
    logger.info("Run finished successfully")
    return 0


def backfill(days: int = BACKFILL_DAYS) -> int:
    """Load `days` of history for all tickers."""
    start = date.today() - timedelta(days=days)
    logger.info("Backfilling from %s", start)
    return run(start)


def incremental() -> int:
    """Load only what's new for each ticker, with a small overlap."""
    latest = get_latest_trade_dates()
    fallback_start = date.today() - timedelta(days=BACKFILL_DAYS)

    starts: dict[str, date] = {}
    for symbol in TICKERS:
        if symbol in latest:
            starts[symbol] = latest[symbol] - timedelta(days=LOOKBACK_DAYS)
        else:
            starts[symbol] = fallback_start
            logger.info("No data for %s yet, backfilling", symbol)

    logger.info("Incremental start dates: %s", starts)
    return run(starts)


def main() -> int:
    parser = argparse.ArgumentParser(description="Stock price pipeline")
    parser.add_argument("mode", choices=["backfill", "incremental"])
    args = parser.parse_args()
    return backfill() if args.mode == "backfill" else incremental()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s"
    )
    sys.exit(main())