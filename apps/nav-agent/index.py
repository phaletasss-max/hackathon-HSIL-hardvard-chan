from typing import Literal
from fastapi import FastAPI
from pydantic import BaseModel, Field, ConfigDict

app = FastAPI(title="RutaSana — synthetic navigation demo", version="0.1.0")

class Scenario(BaseModel):
    model_config = ConfigDict(extra="forbid")
    synthetic: Literal[True]
    district: str = Field(min_length=1, max_length=60, pattern=r"^[A-Za-zÁÉÍÓÚáéíóúÑñÜü -]+$")
    insurance: Literal["SIS", "EsSalud", "private"]
    language: Literal["es", "qu"] = "es"
    urgent_example: bool

@app.get("/")
def home():
    return {"demo": "RutaSana", "docs": "/docs", "synthetic_only": True}

@app.get("/health")
def health():
    return {"status": "ok", "mode": "synthetic"}

@app.post("/navigate")
def navigate(s: Scenario):
    # Explicit simulated flag, not a symptom classifier.
    if s.urgent_example:
        return {"status": "urgent_example", "message_es": "Ejemplo de alarma: buscar atención de emergencia inmediatamente.", "language_verified": s.language == "es", "clinical_assessment": False}
    if s.language == "qu":
        return {"status": "abstain", "message_es": "Traducción pendiente de validación; solicitar apoyo de un intérprete.", "language_verified": False}
    links = {"SIS": "https://www.gob.pe/sis", "EsSalud": "https://www.essalud.gob.pe/", "private": "https://www.gob.pe/susalud"}
    return {"status": "administrative_example", "message_es": "Consultar al asegurador sobre establecimiento asignado y requisitos de referencia. No se ha verificado disponibilidad local.", "source": links[s.insurance], "district_verified": False, "clinical_assessment": False}
