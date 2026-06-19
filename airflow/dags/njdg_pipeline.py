from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

default_args = {
    'owner': 'data_engineer',
    'depends_on_past': False,
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'njdg_medallion_pipeline',
    default_args=default_args,
    description='End-to-end Medallion pipeline for NJDG eCourts data',
    schedule_interval='@daily',
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=['njdg', 'ecourts', 'dbt'],
) as dag:

    # 1. Scraping Tasks (Bronze Layer)
    scrape_njdg = BashOperator(
        task_id='scrape_njdg_portal',
        bash_command='/opt/airflow/pipeline_venv/bin/python3 /opt/airflow/scripts/scrape_njdg.py ',
    )

    scrape_ecourts = BashOperator(
        task_id='scrape_ecourts_cases',
        bash_command='/opt/airflow/pipeline_venv/bin/python3 /opt/airflow/scripts/scrape_ecourts.py ',
    )

    # 2. Data Quality (Great Expectations)
    validate_bronze = BashOperator(
        task_id='validate_bronze_schema',
        bash_command='/opt/airflow/pipeline_venv/bin/python3 /opt/airflow/scripts/validate_bronze.py ',
    )

    # 3. Silver Layer (SCD Type 2)
    run_dbt_snapshots = BashOperator(
        task_id='run_dbt_snapshots',
        bash_command='cd /opt/airflow/dbt_project && /opt/airflow/pipeline_venv/bin/dbt snapshot --profiles-dir .',
    )

    run_dbt_silver = BashOperator(
        task_id='run_dbt_silver_models',
        bash_command='cd /opt/airflow/dbt_project && /opt/airflow/pipeline_venv/bin/dbt run --select silver --profiles-dir .',
    )

    # 4. Gold Layer
    run_dbt_gold = BashOperator(
        task_id='run_dbt_gold_marts',
        bash_command='cd /opt/airflow/dbt_project && /opt/airflow/pipeline_venv/bin/dbt run --select gold --profiles-dir .',
    )

    # Define dependencies
    [scrape_njdg, scrape_ecourts] >> validate_bronze
    validate_bronze >> run_dbt_snapshots >> run_dbt_silver >> run_dbt_gold
