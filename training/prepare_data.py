import os
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(os.environ["PROJECT_ROOT"]) / "runtime"
FEATURES = ["transaction_date", "house_age", "metro_distance", "stores", "latitude", "longitude"]
TARGET = "unit_price"


def prepare_data() -> None:
    ROOT.mkdir(exist_ok=True)
    with urlopen(os.environ["DATA_URL"], timeout=60) as response:
        archive = BytesIO(response.read())
    with ZipFile(archive) as bundle:
        workbook, = [name for name in bundle.namelist() if name.endswith(".xlsx")]
        data = pd.read_excel(BytesIO(bundle.read(workbook))).iloc[:, 1:]
    data.columns = [*FEATURES, TARGET]
    train, holdout = train_test_split(data, test_size=0.30, random_state=42)
    validation, test = train_test_split(holdout, test_size=0.50, random_state=42)
    for name, rows in (("train", train), ("validation", validation), ("test", test)):
        rows.to_csv(ROOT / f"{name}.csv", index=False)
        print(f"{name}: {len(rows)} properties")


if __name__ == "__main__":
    prepare_data()
