"""Convert raw Twelve Data rows into clean, typed records."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation


class TransformError(Exception):
    """Raised when a raw row cannot be converted into a valid record."""


@dataclass(frozen=True)
class StockPrice:
    symbol: str
    trade_date: date
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: int


def transform_row(symbol: str, row: dict) -> StockPrice:
    """Convert one raw API row (all strings) into a typed StockPrice."""
    try:
        return StockPrice(
            symbol=symbol.upper(),
            trade_date=date.fromisoformat(row["datetime"]),
            open=Decimal(row["open"]),
            high=Decimal(row["high"]),
            low=Decimal(row["low"]),
            close=Decimal(row["close"]),
            volume=int(row["volume"]),
        )
    except (KeyError, TypeError, ValueError, InvalidOperation) as exc:
        raise TransformError(
            f"Bad row for {symbol}: {type(exc).__name__} ({row})"
        ) from exc


def transform_rows(symbol: str, rows: list[dict]) -> list[StockPrice]:
    """Convert all raw rows for one symbol, oldest first."""
    records = [transform_row(symbol, row) for row in rows]
    return sorted(records, key=lambda record: record.trade_date)


if __name__ == "__main__":
    from ingestion.twelve_data_client import fetch_daily_prices

    raw_rows = fetch_daily_prices("AAPL", outputsize=5)
    for record in transform_rows("AAPL", raw_rows):
        print(record)