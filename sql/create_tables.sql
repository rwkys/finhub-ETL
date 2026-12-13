CREATE SCHEMA IF NOT EXISTS raw;

CREATE TABLE IF NOT EXISTS raw.stock_prices (
    symbol      TEXT           NOT NULL,
    trade_date  DATE           NOT NULL,
    open        NUMERIC(12, 6) NOT NULL,
    high        NUMERIC(12, 6) NOT NULL,
    low         NUMERIC(12, 6) NOT NULL,
    close       NUMERIC(12, 6) NOT NULL,
    volume      BIGINT         NOT NULL,
    loaded_at   TIMESTAMPTZ    NOT NULL DEFAULT now(),

    PRIMARY KEY (symbol, trade_date),
    CHECK (open > 0 AND high > 0 AND low > 0 AND close > 0),
    CHECK (high >= low),
    CHECK (volume >= 0)
);