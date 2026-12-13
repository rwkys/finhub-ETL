"""Load typed price records into PostgreSQL."""

import logging

from ingestion.db import get_connection
from ingestion.transform import StockPrice

logger = logging.getLogger(__name__)

UPSERT_SQL = """
INSERT INTO raw.stock_prices
    (symbol, trade_date, open, high, low, close, volume)
VALUES
    (%s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (symbol, trade_date) DO UPDATE SET
    open      = EXCLUDED.open,
    high      = EXCLUDED.high,
    low       = EXCLUDED.low,
    close     = EXCLUDED.close,
    volume    = EXCLUDED.volume,
    loaded_at = now()
"""


def load_prices(records: list[StockPrice]) -> int:
    """Upsert records into raw.stock_prices. Returns the number of rows sent."""
    if not records:
        logger.info("No records to load")
        return 0

    params = [
        (
            r.symbol,
            r.trade_date,
            r.open,
            r.high,
            r.low,
            r.close,
            r.volume,
        )
        for r in records
    ]

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.executemany(UPSERT_SQL, params)

    logger.info("Upserted %d rows", len(params))
    return len(params)


if __name__ == "__main__":
    from ingestion.extract import extract_all

    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s"
    )
    all_records, all_failures = extract_all()
    loaded = load_prices(all_records)
    print(f"\nLoaded {loaded} rows")
    if all_failures:
        print("Failures:", all_failures)