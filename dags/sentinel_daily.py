"""Optional Airflow 2 DAG. Install the project/environment on the worker first.

Manual-only research rebuild: no daily generation of purported real records.
The core CLI remains the independently tested pipeline entry point.
"""
from datetime import datetime
from airflow import DAG
from airflow.operators.bash import BashOperator

with DAG('sentinel_research_rebuild', start_date=datetime(2025,1,1), schedule=None, catchup=False, max_active_runs=1, tags=['research','synthetic']) as dag:
    generate=BashOperator(task_id='generate',bash_command='python -m src.sentinel.generate',cwd='/app')
    validate=BashOperator(task_id='validate',bash_command='python -m src.sentinel.validate',cwd='/app')
    train=BashOperator(task_id='train',bash_command='python -m src.sentinel.train',cwd='/app')
    generate >> validate >> train
