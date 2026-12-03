"""Local statistical text retrieval; no network, model downloads or patient records."""
from collections import Counter
from math import log, sqrt
import re
import unicodedata

REFERENCES = {
    "coverage": ["consultar seguro activo", "verificar afiliacion vigencia cobertura", "como saber si estoy asegurado", "comprobar estado del seguro"],
    "appointment": ["pedir cita consulta", "reservar turno de atencion", "programar una cita medica", "agendar consulta con establecimiento"],
    "referral": ["solicitar referencia a especialista", "tramite de derivacion hospital", "referencia para atencion especializada", "derivar a otro establecimiento"],
    "facility": ["ubicar centro de salud asignado", "donde queda establecimiento de atencion", "buscar posta o centro medico", "localizar establecimiento cerca"],
}
MESSAGES = {
    "coverage": "Consulta al asegurador cómo verificar tu afiliación y vigencia. Esta demo no confirma cobertura.",
    "appointment": "Consulta al asegurador o establecimiento el canal oficial para solicitar una cita. No se ha reservado una cita.",
    "referral": "Consulta al establecimiento de origen y al asegurador sobre el procedimiento de referencia. No se ha autorizado una derivación.",
    "facility": "Consulta al asegurador qué establecimiento te corresponde. Esta demo no tiene un directorio local verificado.",
}
SOURCES = {"SIS": "https://www.gob.pe/sis", "EsSalud": "https://www.essalud.gob.pe/", "private": "https://www.gob.pe/susalud"}
KEYWORDS = {"coverage": ("seguro", "afiliacion"), "appointment": ("cita", "turno"), "referral": ("referencia", "derivacion"), "facility": ("establecimiento", "posta")}

def normalize(text):
    return " ".join(re.findall(r"[a-z0-9]+", unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode()))

def features(text):
    tokens = normalize(text).split()
    counts = Counter("w:"+t for t in tokens)
    for token in tokens:
        word = "^"+token+"$"
        counts.update("c:"+word[i:i+3] for i in range(len(word)-2))
    return counts

class Retriever:
    def __init__(self):
        self.items = [(label, features(text)) for label, phrases in REFERENCES.items() for text in phrases]
        df = Counter(f for _, counts in self.items for f in counts)
        self.idf = {f: 1+log((1+len(self.items))/(1+n)) for f,n in df.items()}
        self.vectors = [(label, self.vector(counts)) for label,counts in self.items]

    def vector(self, counts):
        # Unseen features participate in the norm, penalizing out-of-domain text.
        v = {f: (1+log(n))*self.idf.get(f, 1+log(1+len(self.items))) for f,n in counts.items()}
        norm = sqrt(sum(x*x for x in v.values())) or 1
        return {f: x/norm for f,x in v.items()}

    def predict(self, text):
        v = self.vector(features(text))
        best = {label: 0.0 for label in REFERENCES}
        for label, ref in self.vectors:
            best[label] = max(best[label], sum(weight*ref.get(f,0) for f,weight in v.items()))
        ranked = sorted(best.items(), key=lambda item: (-item[1], item[0]))
        (label, similarity), (_, second) = ranked[:2]
        margin = similarity-second
        return {"intent": label if similarity >= .24 and margin >= .045 else "abstain", "similarity": round(similarity,4), "margin": round(margin,4)}

MODEL = Retriever()

def keyword_baseline(text):
    tokens = set(normalize(text).split())
    matches = [label for label, words in KEYWORDS.items() if tokens.intersection(words)]
    return matches[0] if len(matches)==1 else "abstain"

def resolve(text, insurance, language="es", urgent_example=False):
    if urgent_example:
        return {"intent": "urgent_example", "message": "Escenario de alarma simulado: buscar atención de emergencia inmediatamente.", "source": None, "model_used": False, "clinical_assessment": False}
    if language != "es":
        return {"intent": "abstain", "message": "Quechua pendiente de validación. Solicitar apoyo de un intérprete.", "source": None, "model_used": False, "clinical_assessment": False}
    result = MODEL.predict(text)
    intent = result["intent"]
    return {**result, "message": MESSAGES.get(intent, "No hay suficiente evidencia para orientar este escenario. Consultar al personal autorizado."), "source": SOURCES[insurance] if intent in MESSAGES else None, "model_used": True, "clinical_assessment": False}
