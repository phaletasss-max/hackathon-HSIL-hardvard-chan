"""Free-text assistant pipeline: privacy guard -> safety gate -> trained model -> official cards.

Nothing is stored or logged. The raw question is never returned; only the redacted version.
Experimental: free text is outside the preset-only public demo until review gates pass.
"""
import re

from answer_cards import MESSAGES, STEPS, options
from intent import normalize
from privacy_guard import redact
from safety_gate import RESPONSES, check
import trained_model

MAX_QUESTION = 280
INSURERS = ("unknown", "SIS", "EsSalud", "private")
PLACEHOLDER = re.compile(r"\[[A-ZÁÉÍÓÚÑ]+\]")
MENTIONS = (
    ("SIS", re.compile(r"\b(?:sis|seguro integral)\b")),
    ("EsSalud", re.compile(r"\b(?:essalud|es salud|seguro social)\b")),
    ("private", re.compile(r"\b(?:eps|seguro privado|seguro particular)\b")),
)
SUGGESTIONS = ["¿Cómo sé si tengo SIS?", "No tengo seguro, ¿cómo me afilio?", "¿Dónde hay un centro de salud en mi distrito?",
               "¿Cómo saco una cita en EsSalud?", "¿Cómo pido una referencia al hospital?"]


def detect_insurer(text):
    norm = normalize(text)
    found = [name for name, pattern in MENTIONS if pattern.search(norm)]
    return found[0] if len(found) == 1 else None


def _base(clean, removed):
    return {"question_redacted": clean, "pii_removed": removed, "clinical_assessment": False,
            "experimental": True, "stored": False}


def answer(question, insurance="unknown"):
    clean, removed = redact(question[:MAX_QUESTION])
    result = _base(clean, removed)
    gate = check(clean)
    if gate:
        title, message, cards = RESPONSES[gate]
        return {**result, "status": "safety", "intent": "abstain", "gate": gate, "title": title, "message": message,
                "steps": [], "options": [dict(c, review_status="team_review_pending") for c in cards],
                "model": {"used": False, "version": trained_model.VERSION}}
    # Placeholders such as [NOMBRE] are not words the user wrote; keep them away from the model.
    model_text = PLACEHOLDER.sub(" ", clean)
    mentioned = detect_insurer(model_text)
    insurer = mentioned or (insurance if insurance in INSURERS else "unknown")
    prediction = trained_model.get_model().predict(model_text)
    model = {"used": True, "version": trained_model.VERSION, "candidate": prediction["candidate"],
             "confidence": prediction["confidence"], "threshold": prediction["threshold"],
             "top_terms": prediction["top_terms"]}
    intent = prediction["intent"]
    if intent == "abstain":
        return {**result, "status": "abstain", "intent": "abstain", "gate": None,
                "title": "No estoy seguro de haber entendido",
                "message": "Solo oriento sobre seguros de salud, afiliación, establecimientos, citas y referencias. Prueba con otra forma de preguntar.",
                "steps": [], "options": [], "suggestions": SUGGESTIONS, "insurer": insurer, "model": model}
    title, message = MESSAGES[intent]
    return {**result, "status": "answered", "intent": intent, "gate": None, "title": title, "message": message,
            "steps": STEPS[intent], "options": options(intent, insurer, model_text), "insurer": insurer,
            "insurer_from_text": mentioned is not None, "model": model}


def pipeline_predict(text):
    """Intent produced by the full pipeline (used for evaluation, not served)."""
    return answer(text)["intent"]
