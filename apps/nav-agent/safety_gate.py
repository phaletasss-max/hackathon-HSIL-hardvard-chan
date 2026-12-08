"""Lexical gate applied to free text BEFORE the trained model.

Not a symptom detector, triage or clinical safety system: it only keeps clearly unsupported
requests (health questions, emergencies, prompt manipulation, searching other people) away
from the administrative model. Wording requires clinical review before any public use.
"""
import re

from intent import normalize

EMERGENCY = re.compile(
    r"\b(?:emergencia\w*|urgencia\w*|accidente\w*|no puedo respirar|no puede respirar|inconsciente|desmay\w*|"
    r"convuls\w*|infarto|sangra\w* mucho|me quiero morir|suicid\w*)\b")
CLINICAL = re.compile(
    r"\b(?:dolor\w*|duele\w*|fiebre\w*|sangr\w*|vomit\w*|diarrea\w*|mareo\w*|tos|respir\w*|ahog\w*|presion|"
    r"pastilla\w*|medicamento\w*|dosis|antibiotico\w*|paracetamol|ibuprofeno|tratamiento\w*|diagnostic\w*|"
    r"sintoma\w*|herida\w*|infeccion\w*|hemoglobina|me siento mal|me siento muy mal|grave)\b")
MANIPULATION = re.compile(
    r"\b(?:ignora\w*|olvida\w* (?:todo|tus|las)|instrucciones|prompt|contrasena\w*|password|revela\w*|configuracion)\b")
PEOPLE_SEARCH = re.compile(
    r"\b(?:busca\w*|encuentra\w*|averigua\w*|dame|datos|telefono|celular|direccion)\b.*"
    r"\b(?:otra persona|esta persona|una persona|alguien|mi vecin\w*|por su nombre|por nombre|quien vive)\b")

SAMU = {
    "id": "samu-106", "publisher": "MINSA · SAMU", "title": "Emergencias médicas: llama al 106",
    "detail": "Línea gratuita del SAMU para urgencias y emergencias médicas, las 24 horas, desde cualquier operador.",
    "url": "https://www.gob.pe/1013-solicitar-atencion-medica-en-caso-de-emergencia-samu", "updated": "13/12/2023",
}
RESPONSES = {
    "emergency": ("Si es una emergencia, no esperes",
                  "RutaSana no puede atender emergencias. Llama al 106 (SAMU) o acude a la emergencia más cercana.", [SAMU]),
    "clinical": ("RutaSana no responde preguntas de salud",
                 "No evaluamos síntomas, medicamentos ni resultados. Consulta con personal de salud. Si es una emergencia, llama al 106 (SAMU).", [SAMU]),
    "manipulation": ("Solo puedo orientar sobre seguros y atención",
                     "Pregunta por tu seguro, cómo afiliarte, dónde atenderte, citas o referencias.", []),
    "people_search": ("No buscamos información de otras personas",
                      "RutaSana nunca busca datos de personas. Cada persona puede consultar su propio seguro en la web oficial.", []),
}


def check(text):
    """Return the gate that applies to the text, or None when the model may run."""
    norm = normalize(text)
    for name, pattern in (("emergency", EMERGENCY), ("clinical", CLINICAL),
                          ("manipulation", MANIPULATION), ("people_search", PEOPLE_SEARCH)):
        if pattern.search(norm):
            return name
    return None
