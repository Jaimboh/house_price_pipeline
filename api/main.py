import json
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import mlflow.sklearn
import pandas as pd
from fastapi import FastAPI, Request
from pydantic import BaseModel, ConfigDict, Field

from training.prepare_data import FEATURES, ROOT


class Property(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    transaction_date: float = Field(examples=[2013.25])
    house_age: float = Field(ge=0, examples=[17.3])
    metro_distance: float = Field(ge=0, examples=[412.7])
    stores: int = Field(ge=0, examples=[5])
    latitude: float = Field(ge=-90, le=90, examples=[24.9812])
    longitude: float = Field(ge=-180, le=180, examples=[121.5421])


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    selected = json.loads((ROOT / "selected.json").read_text())
    app.state.model = mlflow.sklearn.load_model(selected["model_uri"])
    app.state.run_id = selected["run_id"]
    yield


app = FastAPI(title="House price prediction", lifespan=lifespan)


@app.post("/predict")
def predict(property_data: Property, request: Request) -> dict[str, float | str]:
    frame = pd.DataFrame([property_data.model_dump()], columns=FEATURES)
    price = request.app.state.model.predict(frame)[0]
    return {"predicted_unit_price": float(price), "unit": "10,000 TWD per ping",
            "run_id": request.app.state.run_id}
