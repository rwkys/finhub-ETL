FROM apache/airflow:3.4.1

# dbt gets its own virtual environment so its dependencies cannot clash with Airflow's
RUN python -m venv /home/airflow/dbt_venv \
    && /home/airflow/dbt_venv/bin/pip install --no-cache-dir "dbt-core==1.12.8" "dbt-postgres==1.11.0"

# Packages our ingestion code needs, installed next to Airflow
RUN pip install --no-cache-dir "psycopg[binary]>=3.2,<4" python-dotenv requests