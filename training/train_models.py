import os
import sys

import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

from training.prepare_data import FEATURES, ROOT, TARGET


def train_model(batch: str, trees: int, depth: int) -> None:
    train = pd.read_csv(ROOT / "train.csv")
    valid = pd.read_csv(ROOT / "validation.csv")
    model = RandomForestRegressor(n_estimators=trees, max_depth=depth, random_state=42)
    mlflow.set_experiment(os.environ["MLFLOW_EXPERIMENT_NAME"])
    with mlflow.start_run(run_name=f"trees_{trees}_depth_{depth}", tags={"batch": batch}):
        model.fit(train[FEATURES], train[TARGET])
        predictions = model.predict(valid[FEATURES])
        mlflow.log_params({"n_estimators": trees, "max_depth": depth, "random_state": 42})
        mlflow.log_metric("validation_mae", mean_absolute_error(valid[TARGET], predictions))
        artifact = mlflow.sklearn.log_model(model, name="model", input_example=train[FEATURES].head(1))
        mlflow.set_tag("model_uri", artifact.model_uri)


if __name__ == "__main__":
    train_model(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
