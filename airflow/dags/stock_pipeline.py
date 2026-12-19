from datetime import datetime, timedelta

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

PIPELINE_DIR = "/opt/airflow/pipeline"
DBT = "/home/airflow/dbt_venv/bin/dbt"
DBT_ARGS = (
    f"--project-dir {PIPELINE_DIR}/stock_dbt "
    f"--profiles-dir {PIPELINE_DIR}/stock_dbt/docker_profiles"
)

default_args = {
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="stock_market_pipeline",
    description="Daily load of US stock prices, then dbt models and tests",
    schedule="0 23 * * 1-5",  # 23:00 UTC on weekdays, after the US market closes
    start_date=datetime(2026, 12, 1),
    catchup=False,
    default_args=default_args,
    tags=["stocks", "etl"],
) as dag:
    ingest_prices = BashOperator(
        task_id="ingest_prices",
        bash_command=f"cd {PIPELINE_DIR} && python -m ingestion.main incremental",
    )

    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command=f"{DBT} run {DBT_ARGS}",
    )

    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command=f"{DBT} test {DBT_ARGS}",
    )

    ingest_prices >> dbt_run >> dbt_test