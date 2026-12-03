from typing import Literal
from fastapi import FastAPI
from pydantic import BaseModel, Field, ConfigDict
from deidentifier import redact

app = FastAPI(title="ClinShield — synthetic redaction demo", version="0.1.0")

class TextInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    synthetic: Literal[True]
    text: str = Field(min_length=1, max_length=4000)

@app.get("/")
def home():
    return {"demo": "ClinShield", "docs": "/docs", "synthetic_only": True}

@app.get("/health")
def health():
    return {"status": "ok", "mode": "synthetic"}

@app.post("/redact")
def redact_demo(body: TextInput):
    return redact(body.text)
