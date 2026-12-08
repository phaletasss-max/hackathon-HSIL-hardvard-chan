from typing import Literal
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, HTMLResponse, Response, FileResponse
from pydantic import BaseModel, Field, ConfigDict
from request_guard import SyntheticRequestGuard

app = FastAPI(title="RutaSana — synthetic navigation demo", version="0.3.0")
app.add_middleware(SyntheticRequestGuard)

@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    # Never reflect raw invalid inputs or exception detail in the response.
    return JSONResponse(status_code=422, content={"detail": "Invalid synthetic demo input."}, headers={"Cache-Control": "no-store"})

@app.middleware("http")
async def no_store(request: Request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    return response


class Scenario(BaseModel):
    model_config = ConfigDict(extra="forbid")
    synthetic: Literal[True]
    district: str = Field(min_length=1, max_length=60, pattern=r"^[A-Za-zÁÉÍÓÚáéíóúÑñÜü -]+$")
    insurance: Literal["SIS", "EsSalud", "private"]
    language: Literal["es", "qu"] = "es"
    urgent_example: bool

from web_ui import HTML, CSS, JS

@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home():
    return HTMLResponse(HTML, headers={"Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"})

@app.get("/assets/site.css", include_in_schema=False)
def stylesheet():
    return Response(CSS, media_type="text/css")

@app.get("/assets/site.js", include_in_schema=False)
def script():
    return Response(JS, media_type="application/javascript")

# Fixed routes, no arbitrary path lookup. Local files are synthetic artwork.
ART_ROOT = Path(__file__).resolve().parent / "art"

@app.get("/assets/hero.webp", include_in_schema=False)
def hero_art():
    return FileResponse(ART_ROOT / "hero.webp", media_type="image/webp")

@app.get("/assets/concept.webp", include_in_schema=False)
def concept_art():
    return FileResponse(ART_ROOT / "concept.webp", media_type="image/webp")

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

# Phase 1: public-facing demo accepts only predefined synthetic scenarios.
from benchmark import SCENARIOS, report
from intent import resolve
from source_registry import evidence, public_catalog

class DemoScenario(BaseModel):
    model_config = ConfigDict(extra="forbid")
    synthetic: Literal[True]
    scenario: Literal["coverage", "appointment", "referral", "facility", "outside", "quechua", "urgent"]
    insurance: Literal["SIS", "EsSalud", "private"]

@app.post("/api/demo")
def demo(s: DemoScenario):
    text, language, urgent = SCENARIOS[s.scenario]
    result = resolve(text, s.insurance, language, urgent)
    return {"scenario": s.scenario, "query": text, **result,
            "evidence": evidence(s.insurance, result["intent"])}

@app.get("/api/metrics")
def metrics():
    return report()


@app.get("/api/metrics/challenge")
def challenge_metrics():
    from stress_eval import report as stress_report
    return stress_report()


@app.get("/api/sources")
def sources():
    return public_catalog()


# Experimental free-text assistant: trained local model, no external AI, nothing stored.
from assistant import answer as assistant_answer, MAX_QUESTION

class AskQuestion(BaseModel):
    model_config = ConfigDict(extra="forbid")
    synthetic: Literal[True]
    question: str = Field(min_length=1, max_length=MAX_QUESTION)
    insurance: Literal["unknown", "SIS", "EsSalud", "private"] = "unknown"

@app.post("/api/ask")
def ask(body: AskQuestion):
    return assistant_answer(body.question, body.insurance)

@app.get("/api/metrics/model")
def model_metrics():
    from trained_model import report as model_report
    return model_report()


from impact import ImpactScenario, calculate

@app.post("/api/impact")
def impact_projection(s: ImpactScenario):
    return calculate(s)


from presentation import render as render_presentation, CSP as PRESENTATION_CSP

@app.get("/present", response_class=HTMLResponse, include_in_schema=False)
def present(lang: Literal["en","es"]="en"):
    return HTMLResponse(render_presentation(lang),headers={"Content-Security-Policy":PRESENTATION_CSP})


@app.get("/assets/brand-logo.webp", include_in_schema=False)
def brand_logo():
    return FileResponse(ART_ROOT / "brand-logo.webp", media_type="image/webp")

@app.get("/assets/brand-icon.webp", include_in_schema=False)
def brand_icon():
    return FileResponse(ART_ROOT / "brand-icon.webp", media_type="image/webp")
