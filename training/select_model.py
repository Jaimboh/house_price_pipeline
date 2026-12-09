import json
import os
import sys

import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.metrics import mean_absolute_error

from training.prepare_data import FEATURES, ROOT, TARGET


def select_model(batch: str) -> None:
    runs = mlflow.search_runs(
        experiment_names=[os.environ["MLFLOW_EXPERIMENT_NAME"]],
        filter_string=f"tags.batch = '{batch}' AND attributes.status = 'FINISHED'",
        order_by=["metrics.validation_mae ASC", "attributes.start_time ASC"],
    )
    if runs.empty:
        raise ValueError(f"No completed models for {batch}")
    best = runs.iloc[0]
    uri = best["tags.model_uri"]
    model = mlflow.sklearn.load_model(uri)
    test = pd.read_csv(ROOT / "test.csv")
    error = mean_absolute_error(test[TARGET], model.predict(test[FEATURES]))
    mlflow.MlflowClient().log_metric(best.run_id, "test_mae", error)
    selected = {"run_id": best.run_id, "model_uri": uri}
    temporary = ROOT / "selected.tmp"
    temporary.write_text(json.dumps(selected))
    temporary.replace(ROOT / "selected.json")
    print(selected, "test MAE", error)


if __name__ == "__main__":
    select_model(sys.argv[1])
