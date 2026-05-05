from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime
import pendulum

with DAG(
    dag_id="ETHUSDT_pipeline",
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    schedule="0 * * * *",  
    catchup=False,
) as dag:
    
    run_extract = BashOperator(
        task_id="extract",
        bash_command="PYTHONPATH=/opt/airflow python -m pipelines.ETHUSDT.extract"
    )

    run_transform = BashOperator(
        task_id="transform",
        bash_command="PYTHONPATH=/opt/airflow python -m pipelines.ETHUSDT.transform"
    )

    run_load_azure = BashOperator(
        task_id="load_to_azure",
        bash_command="PYTHONPATH=/opt/airflow python -m pipelines.ETHUSDT.load_azure"
    )

    run_extract >> run_transform >> run_load_azure
