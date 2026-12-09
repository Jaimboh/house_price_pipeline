# House price pipeline

Predict residential property prices per unit area in Sindian, Taiwan. The target is measured in units of 10,000 New Taiwan dollars per ping (about 3.3 square metres). Source: [I-Cheng Yeh, UCI Real Estate Valuation, CC BY 4.0](https://doi.org/10.24432/C5J30W).

## Local setup

Use Bash on Linux or WSL, Python 3.12 and uv. Run these commands from the repository root. Airflow uses its own constrained environment.

```bash
uv venv --python 3.12 ~/.venvs/house_price_model
uv pip install --python ~/.venvs/house_price_model/bin/python -r requirements.txt
uv venv --python 3.12 ~/.venvs/house_price_airflow
uv pip install --python ~/.venvs/house_price_airflow/bin/python apache-airflow==2.10.5 --constraint https://raw.githubusercontent.com/apache/airflow/constraints-2.10.5/constraints-3.12.txt
cp .env.example .env
mkdir -p runtime
```

In each terminal, load the environment from the repository root.

```bash
set -a
source .env
set +a
```

Start the local MLflow UI and artifact server in the first terminal.

```bash
~/.venvs/house_price_model/bin/mlflow server --host 127.0.0.1 --port 5000 --workers 1 --backend-store-uri sqlite:///runtime/mlflow.db --artifacts-destination "$PROJECT_ROOT/runtime/artifacts"
```

In a second terminal, run the complete DAG locally. For the Airflow UI, use `airflow standalone` from the same Airflow environment and trigger the DAG there.

```bash
~/.venvs/house_price_airflow/bin/airflow db migrate
~/.venvs/house_price_airflow/bin/airflow dags test house_price_pipeline
```

Airflow downloads the 414 source transactions and splits them into training, validation and test partitions with seed 42. Each random forest uses 100 or 300 trees and a maximum depth of 5 or 10. The selection task queries the finished runs from that DAG execution, chooses the smallest validation mean absolute error, logs its test error and writes the winning model reference atomically. Open the house_price experiment at http://127.0.0.1:5000 and sort validation_mae in ascending order.

## Inference and demonstration

Start FastAPI after selection completes. Restart the API to load a newly selected model.

```bash
"$MODEL_PYTHON" -m uvicorn api.main:app --host "$API_HOST" --port "$API_PORT"
```

Open http://127.0.0.1:8000/docs and expand POST /predict. Choose **Try it out**, enter the property below and select **Execute**. The local endpoint is POST http://127.0.0.1:8000/predict.

```json
{"transaction_date":2013.25,"house_age":17.3,"metro_distance":412.7,"stores":5,"latitude":24.9812,"longitude":121.5421}
```

For your recording, show the successful DAG tasks, compare the four validation errors in MLflow, open the winning run and then execute the Swagger request. Read the prediction with its unit and match the response run ID to MLflow.

## Recorded experiment

| Trees | Maximum depth | Validation MAE |
|---:|---:|---:|
| 300 | 10 | 4.996267 |
| 100 | 10 | 5.034362 |
| 300 | 5 | 5.320664 |
| 100 | 5 | 5.357300 |

The selected run was `671f78fdd506494f9ccfb6f40819495d`. Its held-out test MAE was 3.777974. The example property matched zero records and returned 40.534253 in units of 10,000 TWD per ping, approximately 405,343 TWD per ping. Future DAG executions generate new run IDs.

Download the [assignment report](docs/assignment_report.docx) for the MLflow and Swagger screenshots. For the Airflow portion of your own video, show the six task states from the recorded local run:

```bash
~/.venvs/house_price_airflow/bin/airflow tasks states-for-dag-run house_price_pipeline 'manual__2026-12-09T08:57:54.237959+00:00'
```
