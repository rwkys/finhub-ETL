# Stock Market Data Pipeline
![CI](https://github.com/rwkys/finhub-ETL/actions/workflows/ci.yml/badge.svg)

An end-to-end data pipeline for daily US stock prices. It fetches data from the Twelve Data API, loads it into PostgreSQL, models it with dbt, runs on a schedule in Airflow, and serves a Metabase dashboard. The whole stack runs locally with Docker Compose.

The pipeline covers five tickers (AAPL, MSFT, NVDA, AMZN, GOOGL) with about two years of daily OHLCV data (open, high, low, close, volume).

## Architecture

```mermaid
flowchart LR
    API["Twelve Data API"] --> ING["Python ingestion<br/>(extract, transform, load)"]
    ING -->|"upsert"| RAW

    subgraph PG["PostgreSQL"]
        RAW["raw.stock_prices"] --> STG["dbt_dev.stg_stock_prices<br/>(view)"]
        STG --> MART["dbt_dev.fct_stock_daily<br/>(table)"]
    end

    MART --> MB["Metabase dashboard"]

    AF["Airflow DAG<br/>weekdays 23:00 UTC"] -.-> ING
    AF -.->|"dbt run, dbt test"| STG
```

## Dashboard

![Stock market overview dashboard in Metabase](docs/images/dashboard.png)

## Tech stack

| Layer | Tool | Role |

| Layer | Tool | Role |
|---|---|---|
| Source | Twelve Data API | Daily OHLCV prices (free tier: 8 calls/min) |
| Ingestion | Python (requests, psycopg) | Extract, transform, load into the raw table |
| Storage | PostgreSQL 17 | Raw, staging and mart layers |
| Transformation | dbt Core + dbt-postgres | Staging view, fact table, data quality tests |
| Orchestration | Apache Airflow 3 | Daily schedule, retries, task ordering |
| Dashboard | Metabase | Charts on top of the fact table |
| Runtime | Docker Compose | Databases, Airflow and Metabase in containers |

## Key design decisions

- **Idempotent loads.** The loader uses `INSERT ... ON CONFLICT (symbol, trade_date) DO UPDATE`, so re-running a load never creates duplicates.
- **Incremental loading with an overlap.** Each run starts three days before the latest stored date, which overwrites partial or revised rows. A ticker with no data gets a full two-year backfill.
- **Layered models.** Raw data stays untouched in `raw.stock_prices`. dbt builds a cleaned staging view and a `fct_stock_daily` table with daily returns and a 20-day moving average.
- **Data quality at the model layer.** dbt tests check for nulls, valid tickers, unique keys, consistent prices and extreme daily returns (the last one warns instead of failing).
- **Failure handling.** The Airflow DAG runs ingestion, then `dbt run`, then `dbt test`. A failed task stops the chain and is retried twice, five minutes apart.
- **Least privilege.** Metabase connects through a read-only database user.
- **No secrets in the repo.** All credentials come from `.env`, which is git-ignored. `.env.example` lists the variables.

## Limits and scaling

This is a small, local pipeline: 5 tickers, about 2,500 rows. These are the places it would break first as it grows, and what I would change.

- **API quota is the real ceiling.** The free Twelve Data tier allows 8 calls per minute and 800 per day. Ingestion sleeps 8 seconds between tickers to stay under the minute limit, so a run of 5 tickers takes about 40 seconds. Fetching tickers in parallel would not help, because the quota is shared. Going past a few dozen tickers needs a paid plan.
- **Sequential fetching.** Tickers are fetched one after another, so run time grows linearly with their number. With a higher quota the loop could be parallelised, with a rate limiter to respect the cap.
- **Row-by-row upserts.** Loading uses `executemany` with `INSERT ... ON CONFLICT DO UPDATE`. That is simple and safe to rerun at this size. For millions of rows the next step would be `COPY` into a staging table followed by a single merge.
- **Full rebuild of the mart.** `fct_stock_daily` is a table that dbt rebuilds on every run. At this size that is instant. With much more data it should become an incremental model.
- **Single-node setup.** One Postgres container, Airflow with `LocalExecutor`, and no failure alerts yet. A red DAG run is visible in the Airflow UI but nobody is notified.