# House price prediction pipeline

This project trains four random forest models to estimate residential property prices in Sindian, Taiwan. Apache Airflow runs the experiment, MLflow tracks each model, and FastAPI serves the model with the lowest validation mean absolute error (MAE). Prices are expressed in units of 10,000 New Taiwan dollars (TWD) per ping, about 3.3 square metres. [UCI Real Estate Valuation dataset, I-Cheng Yeh, CC BY 4.0](https://doi.org/10.24432/C5J30W)

## Run from a fresh clone

Install Git and Docker with Docker Compose, and start Docker. On Windows or macOS, Docker Desktop provides the container runtime. Use your usual terminal, including PowerShell on Windows. Docker supplies Python, Airflow and the project dependencies.

```text
git clone https://github.com/Jaimboh/house_price_pipeline.git
cd house_price_pipeline
docker compose up --build -d
```

The first run downloads dependencies and the dataset. Compose starts MLflow, runs the Airflow DAG, then starts FastAPI when training and model selection finish. To check progress, run these commands from the same folder:

```text
docker compose logs train
docker compose ps -a
```

A successful run shows six completed Airflow tasks, an exited training container with code 0, and running MLflow and API services. In MLflow, open the **house_price** experiment and compare the four runs by **validation_mae**. The smallest value identifies the winner. [Local MLflow UI](http://127.0.0.1:5000)

## Request a prediction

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

The endpoint is `POST http://127.0.0.1:8000/predict`. A successful request returns HTTP 200. Compare the response’s `run_id` with the winning MLflow run ID. Each training execution creates new run IDs.

## Stop the project

Run `docker compose down` from the repository folder. The named Docker volume retains the experiments and model artifacts.

## Reference results

| Trees | Maximum depth | Validation MAE |
|---:|---:|---:|
| 300 | 10 | 4.996267 |
| 100 | 10 | 5.034362 |
| 300 | 5 | 5.320664 |
| 100 | 5 | 5.357300 |

In the recorded experiment, the 300-tree model with maximum depth 10 achieved a held-out test MAE of **3.777974**. The example request returned **40.534253**, approximately **405,343 TWD per ping**. The report includes screenshots of the runs, model selection and API response. The full-browser demonstration follows the same experiment from the results summary through a live prediction. [Experiment report](docs/assignment_report.docx) · [Results PDF](docs/experiment_results.pdf) · [Demonstration video](docs/project_demonstration.mp4)
