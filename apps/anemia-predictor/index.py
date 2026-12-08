"""HemoAndes web: evidence from ENDES and a nine-question points table to prioritise anaemia follow-up."""
from typing import Literal

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse, Response
from pydantic import BaseModel, ConfigDict

from evidence import summary
from request_guard import BodyGuard
from scoring import public_table, score
from web_ui import CSS, HTML, ICON, JS

CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self'; "
       "base-uri 'none'; frame-ancestors 'none'; form-action 'none'")

app = FastAPI(
    title="HemoAndes",
    version="1.0.0",
    description="Priorización de la búsqueda de anemia infantil con una tabla de puntos construida y validada con "
                "microdatos públicos ENDES (INEI). No diagnostica ni reemplaza el dosaje de hemoglobina.",
)
app.add_middleware(BodyGuard)


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    # Never reflect the submitted values or validation internals.
    return JSONResponse(status_code=422, content={"detail": "Respuesta no válida: elige una opción en cada pregunta."})


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    return response


class Answers(BaseModel):
    """One option per question; categories only, so nothing here identifies a person."""
    model_config = ConfigDict(extra="forbid")
    age_band: Literal["6-11", "12-17", "18-23", "24-35"]
    female: Literal["1", "0"]
    altitude_band: Literal["<500", "500-1999", ">=2000"]
    natural_region: Literal["Lima Metropolitana", "Resto Costa", "Sierra", "Selva"]
    mother_education: Literal["higher", "secondary", "primary_or_less", "not_in_household"]
    stunting: Literal["no", "yes"]
    flush_toilet: Literal["1", "0"]
    electricity: Literal["1", "0"]
    young_siblings: Literal["0", "1+"]


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home():
    return HTMLResponse(HTML, headers={"Content-Security-Policy": CSP})


@app.get("/assets/site.css", include_in_schema=False)
def stylesheet():
    return Response(CSS, media_type="text/css")


@app.get("/assets/site.js", include_in_schema=False)
def script():
    return Response(JS, media_type="application/javascript")


@app.get("/favicon.svg", include_in_schema=False)
def favicon():
    return Response(ICON, media_type="image/svg+xml")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/scorecard")
def scorecard():
    """The published points table, thresholds and what was observed per tier in 2024-2025."""
    return public_table()


@app.get("/api/evidence")
def evidence():
    """Aggregated validation results (no individual records)."""
    return summary()


@app.post("/api/score")
def score_answers(answers: Answers):
    """Points, priority tier and the anaemia share observed for that tier in held-out survey years."""
    return score(answers.model_dump())
