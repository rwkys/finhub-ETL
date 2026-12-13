"""Pipeline entry point: backfill historical daily prices."""

import logging
import sys
from datetime import date, timedelta

from ingestion.extract import extract_all
from ingestion.load import load_prices

logger = logging.getLogger(__name__)

BACKFILL_DAYS = 730  # about two years


def backfill(days: int = BACKFILL_DAYS) -> int:
    """Load `days` of history for all tickers. Returns a process exit code."""
    start = date.today() - timedelta(days=days)
    logger.info("Backfilling from %s", start)

    records, failures = extract_all(outputsize=None, start_date=start)
    load_prices(records)

    if failures:
        logger.error("Backfill finished with failures: %s", list(failures))
        return 1
    logger.info("Backfill finished successfully")
    return 0


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s"
    )
    sys.exit(backfill())