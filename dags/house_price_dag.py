import os
from datetime import datetime, timezone

from airflow import DAG
from airflow.operators.bash import BashOperator

with DAG("house_price_pipeline", start_date=datetime(2025, 1, 1, tzinfo=timezone.utc),
         schedule=None, catchup=False, max_active_runs=1,
         default_args={"cwd": os.environ["PROJECT_ROOT"]}) as dag:
    prepare = BashOperator(task_id="prepare_data", bash_command='"$MODEL_PYTHON" -m training.prepare_data')
    select = BashOperator(task_id="select_model", append_env=True, env={"BATCH": "{{ run_id }}"},
                          bash_command='"$MODEL_PYTHON" -m training.select_model "$BATCH"')
    for trees in (100, 300):
        for depth in (5, 10):
            train = BashOperator(
                task_id=f"train_{trees}_{depth}", append_env=True, env={"BATCH": "{{ run_id }}"},
                bash_command=f'"$MODEL_PYTHON" -m training.train_models "$BATCH" {trees} {depth}',
            )
            prepare >> train >> select
