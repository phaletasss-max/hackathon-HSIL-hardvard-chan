from functools import lru_cache
from typing import Literal
import numpy as np
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import average_precision_score, brier_score_loss

app = FastAPI(title="HemoAndes — synthetic ML demo", version="0.1.0")

@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    # Never reflect raw invalid inputs or exception detail in the response.
    return JSONResponse(status_code=422, content={"detail": "Invalid synthetic demo input."}, headers={"Cache-Control": "no-store"})

@app.middleware("http")
async def no_store(request: Request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response

FEATURES = ["age_months", "weight_kg", "height_cm", "altitude_m", "maternal_indicator", "district_code_demo"]
SCENARIOS = {"A": [9, 8.1, 70, 3500, 1, 0], "B": [30, 13.5, 94, 2300, 0, 1]}

class Demo(BaseModel):
    model_config = ConfigDict(extra="forbid")
    synthetic: Literal[True]
    scenario: Literal["A", "B"]

@lru_cache(maxsize=1)
def fit_demo():
    rng = np.random.default_rng(2027)
    n = 600
    age = rng.integers(6, 36, n)
    weight = 6 + age * .24 + rng.normal(0, .8, n)
    height = 62 + age * 1.1 + rng.normal(0, 3, n)
    altitude = rng.integers(100, 4400, n)
    maternal = rng.integers(0, 2, n)
    district = rng.integers(0, 2, n)
    X = np.column_stack([age, weight, height, altitude, maternal, district])
    # Arbitrary artificial label generation, NOT a medical relationship.
    z = .6 * maternal - .04 * age + .0002 * altitude + .3 * district
    p = 1 / (1 + np.exp(-z))
    y = rng.binomial(1, p)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=.25, random_state=2027, stratify=y)
    model = make_pipeline(StandardScaler(), LogisticRegression(random_state=2027))
    model.fit(Xtr, ytr)
    pred = model.predict_proba(Xte)[:, 1]
    return model, {"synthetic_auprc": float(average_precision_score(yte, pred)), "synthetic_brier": float(brier_score_loss(yte, pred)), "test_size": len(yte)}

@app.get("/")
def home():
    return {"demo": "HemoAndes", "docs": "/docs", "synthetic_only": True}

@app.get("/health")
def health():
    return {"status": "ok", "mode": "synthetic"}

@app.post("/demo-score")
def score(d: Demo):
    model, metrics = fit_demo()
    return {"scenario": d.scenario, "synthetic_score": float(model.predict_proba([SCENARIOS[d.scenario]])[0, 1]), "metrics": metrics, "clinical_validity": False, "features": FEATURES}
