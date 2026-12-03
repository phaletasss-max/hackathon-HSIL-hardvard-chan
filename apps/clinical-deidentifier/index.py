from typing import Literal
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, ConfigDict
from deidentifier import redact

app = FastAPI(title="ClinShield — synthetic redaction demo", version="0.1.0")

@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    # Never reflect raw invalid inputs or exception detail in the response.
    return JSONResponse(status_code=422, content={"detail": "Invalid synthetic demo input."}, headers={"Cache-Control": "no-store"})

@app.middleware("http")
async def no_store(request: Request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response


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
