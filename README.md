Stock market data is messy: missing trading days, duplicate API responses, late-arriving prices. This pipeline ingests daily market data from Finnhub, uses dbt to enforce schema contracts and data quality tests at every layer, and delivers a clean, query-ready fact table to a dashboard — so analysts can trust the numbers without manually verifying them as they deserve.

Every morning, this pipeline has already fetched the previous day's stock data and loaded it into a clean, analysis-ready fact table — no manual exports. It's built to be idempotent and testable: re-running a failed Airflow DAG won't corrupt your data, and dbt tests catch bad rows before they reach the dashboard. Includes a scaling analysis of what breaks first at 10x data volume.

~RW

TL;DR:
End-to-end stock market ETL pipeline using Finnhub, Python, PostgreSQL, Airflow and dbt
