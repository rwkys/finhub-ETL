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