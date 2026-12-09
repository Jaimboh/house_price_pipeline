# House price prediction pipeline

This project trains four random forest models to estimate residential property prices in Sindian, Taiwan. Apache Airflow runs the experiment, MLflow tracks each model, and FastAPI serves the model with the lowest validation mean absolute error (MAE). Prices are expressed in units of 10,000 New Taiwan dollars (TWD) per ping, about 3.3 square metres. [UCI Real Estate Valuation dataset, I-Cheng Yeh, CC BY 4.0](https://doi.org/10.24432/C5J30W)

## 1. Clone and install

Use Linux or Windows Subsystem for Linux (WSL) with Bash, Git, Python 3.12 and uv. The first run needs internet access to install dependencies and download the dataset. The local services use ports 5000 and 8000.

```bash
git clone https://github.com/Jaimboh/house_price_pipeline.git
cd house_price_pipeline
mkdir -p "$HOME/.venvs" runtime
uv venv --python 3.12 "$HOME/.venvs/house_price_model"
uv pip install --python "$HOME/.venvs/house_price_model/bin/python" -r requirements.txt
uv venv --python 3.12 "$HOME/.venvs/house_price_airflow"
uv pip install --python "$HOME/.venvs/house_price_airflow/bin/python" apache-airflow==2.10.5 \
  --constraint https://raw.githubusercontent.com/apache/airflow/constraints-2.10.5/constraints-3.12.txt
cp .env.example .env
```

Airflow uses a separate environment for its dependency constraints. **Open two terminals in the cloned repository root.** In each terminal, load the local settings before running the commands below. The working directory matters because the settings use it to locate the DAG and model files.

```bash
set -a
source .env
set +a
```

## 2. Start MLflow in terminal 1

```bash
"$HOME/.venvs/house_price_model/bin/mlflow" server \
  --host 127.0.0.1 --port 5000 --workers 1 \
  --backend-store-uri sqlite:///runtime/mlflow.db \
  --artifacts-destination "$PROJECT_ROOT/runtime/artifacts"
```

Leave this terminal running through training and prediction. When the interface opens, proceed to terminal 2. [Local MLflow UI](http://127.0.0.1:5000)

## 3. Train and select a model in terminal 2

```bash
AIRFLOW="$HOME/.venvs/house_price_airflow/bin/airflow"
"$AIRFLOW" db migrate
"$AIRFLOW" dags test house_price_pipeline
cat runtime/selected.json
```

The DAG executes six tasks locally. It splits 414 transactions into 289 training, 62 validation and 63 test examples using seed 42. Four training tasks each log a model, its hyperparameters and its validation MAE. The selection task compares runs from this DAG execution, evaluates the winner on the held-out test set and writes its run ID and model URI to `runtime/selected.json`.

Verify that the DAG output ends with `state=success`. In MLflow, open the **house_price** experiment and compare **validation_mae** across the four new runs. The run with the smallest value should have the same ID as `runtime/selected.json`.

## 4. Start FastAPI and request a prediction

After the DAG succeeds, start the API in terminal 2. It loads the selected model at startup. Restart it after a new training run to serve the new winner.

```bash
"$MODEL_PYTHON" -m uvicorn api.main:app --host "$API_HOST" --port "$API_PORT"
```

Open Swagger, expand **POST /predict**, select **Try it out**, paste the property below and select **Execute**. The combination of six inputs was checked against all 414 source records and is unseen. [Local Swagger UI](http://127.0.0.1:8000/docs)

```json
{
  "transaction_date": 2013.25,
  "house_age": 17.3,
  "metro_distance": 412.7,
  "stores": 5,
  "latitude": 24.9812,
  "longitude": 121.5421
}
```

The endpoint is `POST http://127.0.0.1:8000/predict`. A successful request returns HTTP 200. Compare the response’s `run_id` with the ID in your local `runtime/selected.json`. Each training execution creates new run IDs.

## Reference results

| Trees | Maximum depth | Validation MAE |
|---:|---:|---:|
| 300 | 10 | 4.996267 |
| 100 | 10 | 5.034362 |
| 300 | 5 | 5.320664 |
| 100 | 5 | 5.357300 |

In the recorded experiment, the 300-tree model with maximum depth 10 achieved a held-out test MAE of **3.777974**. The example request returned **40.534253**, approximately **405,343 TWD per ping**. The report includes screenshots of the runs, model selection and API response. [Experiment report](docs/assignment_report.docx)
