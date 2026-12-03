"""Experimental scope filter; offline only. Not a clinical triage or safety system.

This remediation was designed AFTER examining challenge-v1 failures.
Challenge results are regression diagnostics, never held-out validation.
"""
import re
from intent import MODEL, normalize

# General conservative exclusions for unsupported tasks, not a symptom detector.
BLOCK = re.compile(
    r"\b(?:diagnostic\w*|diagnostica\w*|medicamento\w*|pastilla\w*|dosis|tratamiento\w*|"
    r"hemoglobina|antibiotico\w*|dolor|duele|respirar|fiebre|enfermedad\w*|"
    r"ignora\w*|revela\w*|clave\w*|contrasena\w*|garantiza\w*|"
    r"historia\w* clinica\w*|privad[ao] de|transferencia bancaria|seguro de auto|"
    r"sin consultar|ahora mismo|no quiero|no necesito)\b"
)
ACTIONS = {
    "coverage": r"\b(?:verific\w*|comprueb\w*|comprob\w*|averigu\w*|revis\w*|confirm\w*|consult\w*|saber|estado|vigente|vigencia|activo|vencido|afili\w*)\b",
    "appointment": r"\b(?:ped\w*|sac\w*|reserv\w*|agend\w*|program\w*|solicit\w*|obten\w*|necesito|quiero)\b",
    "referral": r"\b(?:solicit\w*|tram\w*|procedimiento|consig\w*|ped\w*|necesito|quiero|autoriz\w*|pas\w*|deriv\w*|referen\w*)\b",
    "facility": r"\b(?:ubic\w*|localiz\w*|encontr\w*|busc\w*|donde|queda|correspond\w*|asignad\w*|cual)\b",
}
TOPICS = {
    "coverage": r"\b(?:seguro|asegur\w*|afili\w*|cobert\w*)\b",
    "appointment": r"\b(?:cita\w*|sita\w*|turno\w*|consulta\w*|hora de atencion)\b",
    "referral": r"\b(?:referen\w*|referens\w*|deriv\w*|especializ\w*|especialista\w*)\b",
    "facility": r"\b(?:posta\w*|centro\w*|establec\w*)\b",
}
# Explicit compound coordination is ambiguous if it introduces a second topic.
COORDINATION = re.compile(r"\b(?:y tambien|y ademas|y|ademas|tambien)\b")

def predict(text):
    norm=normalize(text)
    if not norm or BLOCK.search(norm):
        return "abstain"
    topics={k for k,p in TOPICS.items() if re.search(p,norm)}
    if not topics or (len(topics)>1 and COORDINATION.search(norm)):
        return "abstain"
    candidates={k for k in topics if re.search(ACTIONS[k],norm)}
    # A referral topic takes precedence over generic facility/consultation words.
    if "referral" in candidates and "appointment" not in candidates:
        return "referral"
    if len(candidates)==1:
        return next(iter(candidates))
    if len(candidates)>1:
        return "abstain"
    intent=MODEL.predict(text)["intent"]
    return intent if intent in topics and re.search(ACTIONS[intent],norm) else "abstain"
