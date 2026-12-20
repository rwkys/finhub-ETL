"""Unit tests for the date logic and exit codes in ingestion.main."""

from datetime import date, timedelta

import pytest

from ingestion import main
from ingestion.load import UPSERT_SQL


@pytest.fixture
def captured_run(monkeypatch):
    """Replace run() so nothing is fetched or loaded; record what it receives."""
    calls = []

    def fake_run(start_date):
        calls.append(start_date)
        return 0

    monkeypatch.setattr(main, "run", fake_run)
    return calls


def test_incremental_starts_three_days_before_latest_date(monkeypatch, captured_run):
    monkeypatch.setattr(main, "TICKERS", ["AAPL"])
    monkeypatch.setattr(
        main, "get_latest_trade_dates", lambda: {"AAPL": date(2026, 12, 18)}
    )

    main.incremental()

    assert captured_run == [{"AAPL": date(2026, 12, 15)}]


def test_incremental_backfills_ticker_with_no_data(monkeypatch, captured_run):
    monkeypatch.setattr(main, "TICKERS", ["AAPL", "NVDA"])
    monkeypatch.setattr(
        main, "get_latest_trade_dates", lambda: {"AAPL": date(2026, 12, 18)}
    )

    main.incremental()

    starts = captured_run[0]
    assert starts["AAPL"] == date(2026, 12, 15)
    assert starts["NVDA"] == date.today() - timedelta(days=730)


def test_incremental_ignores_symbols_outside_ticker_list(monkeypatch, captured_run):
    monkeypatch.setattr(main, "TICKERS", ["AAPL"])
    monkeypatch.setattr(
        main,
        "get_latest_trade_dates",
        lambda: {"AAPL": date(2026, 12, 18), "TSLA": date(2026, 12, 18)},
    )

    main.incremental()

    assert list(captured_run[0]) == ["AAPL"]


def test_backfill_starts_730_days_ago(captured_run):
    main.backfill()

    assert captured_run == [date.today() - timedelta(days=730)]


def test_run_returns_zero_when_nothing_failed(monkeypatch):
    monkeypatch.setattr(main, "extract_all", lambda **kwargs: ([], {}))
    monkeypatch.setattr(main, "load_prices", lambda records: 0)

    assert main.run(date(2026, 1, 1)) == 0


def test_run_returns_one_when_a_ticker_failed(monkeypatch):
    monkeypatch.setattr(main, "extract_all", lambda **kwargs: ([], {"AAPL": "boom"}))
    monkeypatch.setattr(main, "load_prices", lambda records: 0)

    assert main.run(date(2026, 1, 1)) == 1


def test_run_still_loads_good_records_when_a_ticker_failed(monkeypatch):
    loaded = []
    monkeypatch.setattr(
        main, "extract_all", lambda **kwargs: (["row"], {"AAPL": "boom"})
    )
    monkeypatch.setattr(main, "load_prices", lambda records: loaded.extend(records))

    main.run(date(2026, 1, 1))

    assert loaded == ["row"]


def test_upsert_overwrites_on_conflict():
    sql = " ".join(UPSERT_SQL.split())

    assert "ON CONFLICT (symbol, trade_date) DO UPDATE" in sql