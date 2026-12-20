from dataclasses import FrozenInstanceError
from datetime import date
from decimal import Decimal

import pytest

from ingestion.transform import (
    StockPrice,
    TransformError,
    transform_row,
    transform_rows,
)


def make_row(**overrides):
    """A valid raw API row (all values are strings, as Twelve Data returns them)."""
    row = {
        "datetime": "2026-12-18",
        "open": "100.50",
        "high": "102.25",
        "low": "99.75",
        "close": "101.10",
        "volume": "1234567",
    }
    row.update(overrides)
    return row


def test_transform_row_converts_types():
    record = transform_row("AAPL", make_row())
    assert record == StockPrice(
        symbol="AAPL",
        trade_date=date(2026, 12, 18),
        open=Decimal("100.50"),
        high=Decimal("102.25"),
        low=Decimal("99.75"),
        close=Decimal("101.10"),
        volume=1234567,
    )


def test_prices_are_decimal_not_float():
    record = transform_row("AAPL", make_row(close="0.1"))
    assert isinstance(record.close, Decimal)
    assert record.close == Decimal("0.1")


def test_symbol_is_uppercased():
    assert transform_row("aapl", make_row()).symbol == "AAPL"


@pytest.mark.parametrize(
    "field", ["datetime", "open", "high", "low", "close", "volume"]
)
def test_missing_field_raises_transform_error(field):
    row = make_row()
    del row[field]
    with pytest.raises(TransformError):
        transform_row("AAPL", row)


@pytest.mark.parametrize(
    "field, value",
    [
        ("open", "abc"),
        ("close", ""),
        ("volume", "12.5"),
        ("datetime", "18-12-2026"),
    ],
)
def test_invalid_value_raises_transform_error(field, value):
    with pytest.raises(TransformError):
        transform_row("AAPL", make_row(**{field: value}))


def test_transform_rows_returns_oldest_first():
    rows = [
        make_row(datetime="2026-12-18"),
        make_row(datetime="2026-12-16"),
        make_row(datetime="2026-12-17"),
    ]
    records = transform_rows("AAPL", rows)
    assert [r.trade_date for r in records] == [
        date(2026, 12, 16),
        date(2026, 12, 17),
        date(2026, 12, 18),
    ]


def test_one_bad_row_fails_the_whole_symbol():
    rows = [make_row(), make_row(open="x")]
    with pytest.raises(TransformError):
        transform_rows("AAPL", rows)


def test_records_are_immutable():
    record = transform_row("AAPL", make_row())
    with pytest.raises(FrozenInstanceError):
        record.close = Decimal("1")



@pytest.mark.parametrize(
    "field", ["datetime", "open", "high", "low", "close", "volume"]
)
def test_null_value_raises_transform_error(field):
    with pytest.raises(TransformError):
        transform_row("AAPL", make_row(**{field: None}))