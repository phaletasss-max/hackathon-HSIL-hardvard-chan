"""HemoAndes points table: nine questions answered without a blood test, 0-19 points.

The points come from scorecard.json (built offline by pipeline/train.py). This module only adds the
Spanish wording and checks at import time that both describe exactly the same answers.
Nothing is stored or logged; answers are categories, never names or document numbers.
"""
from evidence import SCORECARD

QUESTIONS = (
    ("age_band", "Edad de la niña o el niño", (
        ("6-11", "6 a 11 meses"), ("12-17", "12 a 17 meses"), ("18-23", "18 a 23 meses"), ("24-35", "24 a 35 meses"))),
    ("female", "Sexo", (("1", "Niña"), ("0", "Niño"))),
    ("altitude_band", "Altitud del lugar donde vive", (
        ("<500", "Menos de 500 m"), ("500-1999", "De 500 a 1999 m"), (">=2000", "2000 m o más"))),
    ("natural_region", "Región natural", (
        ("Lima Metropolitana", "Lima Metropolitana"), ("Resto Costa", "Resto de la costa"),
        ("Sierra", "Sierra"), ("Selva", "Selva"))),
    ("mother_education", "Educación de la madre", (
        ("higher", "Superior"), ("secondary", "Secundaria"), ("primary_or_less", "Primaria o sin estudios"),
        ("not_in_household", "La madre no vive en el hogar"))),
    ("stunting", "Talla baja para la edad en el último control", (("no", "No"), ("yes", "Sí"))),
    ("flush_toilet", "Baño conectado a la red pública", (("1", "Sí"), ("0", "No"))),
    ("electricity", "Electricidad en la vivienda", (("1", "Sí"), ("0", "No"))),
    ("young_siblings", "Otra niña u otro niño menor de 5 años en el hogar", (("0", "No"), ("1+", "Sí"))),
)

TIERS = {
    "high": {"label": "Prioridad alta", "action": "Buscar primero: confirmar que tenga su dosaje de hemoglobina al día y su seguimiento."},
    "medium": {"label": "Prioridad media", "action": "Incluir en la siguiente ronda de visitas o llamadas."},
    "routine": {"label": "Prioridad habitual", "action": "Seguimiento según el calendario de controles CRED."},
}
REMINDER = ("Todas las niñas y los niños deben tener su tamizaje de hemoglobina según la norma vigente. "
            "Esta tabla solo ordena a quién buscar primero; no reemplaza el dosaje ni el criterio del personal de salud.")

POINTS = SCORECARD["points"]
THRESHOLDS = SCORECARD["tiers"]
MAX_POINTS = sum(max(options.values()) for options in POINTS.values())


def _check():
    wording = {key: {value for value, _ in options} for key, _, options in QUESTIONS}
    table = {key: set(options) for key, options in POINTS.items()}
    if wording != table:
        raise RuntimeError("scoring.QUESTIONS and scorecard.json describe different answers")
    if not 0 < THRESHOLDS["medium"] < THRESHOLDS["high"] <= MAX_POINTS:
        raise RuntimeError("tier thresholds out of range")


_check()


def tier_for(points):
    if points >= THRESHOLDS["high"]:
        return "high"
    if points >= THRESHOLDS["medium"]:
        return "medium"
    return "routine"


def score(answers):
    """answers: {question key: answer value}, already validated against the allowed values."""
    breakdown = []
    for key, question, options in QUESTIONS:
        value = answers[key]
        breakdown.append({"question": question, "answer": dict(options)[value], "points": POINTS[key][value]})
    total = sum(item["points"] for item in breakdown)
    tier = tier_for(total)
    observed = SCORECARD["tiers_validation"][tier]
    return {
        "points": total,
        "max_points": MAX_POINTS,
        "tier": tier,
        "tier_label": TIERS[tier]["label"],
        "action": TIERS[tier]["action"],
        "observed_prevalence": observed["prevalence"],
        "share_of_children": observed["share_of_children"],
        "share_of_cases": observed["share_of_anaemia_cases"],
        "observed_in": "ENDES 2024-2025, datos no usados para construir la tabla",
        "breakdown": breakdown,
        "reminder": REMINDER,
        "diagnosis": False,
    }


def public_table():
    """The full points table as published (for print and for /api/scorecard)."""
    return {
        "version": SCORECARD["version"],
        "max_points": MAX_POINTS,
        "thresholds": {"high": THRESHOLDS["high"], "medium": THRESHOLDS["medium"]},
        "questions": [{"key": key, "question": question,
                       "answers": [{"value": value, "label": label, "points": POINTS[key][value]} for value, label in options]}
                      for key, question, options in QUESTIONS],
        "tiers": {key: {**TIERS[key], **SCORECARD["tiers_validation"][key]} for key in TIERS},
        "trained_on": SCORECARD["trained_on"],
        "validated_on": SCORECARD["validated_on"],
    }
