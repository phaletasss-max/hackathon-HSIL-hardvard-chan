"""Remove direct identifiers from free text before any processing.

Removed values are never stored, logged or returned: only the type of what was removed.
Regex-based and incomplete by design; it reduces exposure, it does not anonymise.
"""
import re

PLACEHOLDERS = {
    "email": "[CORREO]", "phone": "[TELÉFONO]", "ruc": "[RUC]", "dni": "[DNI]",
    "number": "[NÚMERO]", "name": "[NOMBRE]", "address": "[DIRECCIÓN]",
}
PATTERNS = (
    ("email", re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")),
    ("phone", re.compile(r"(?<!\d)(?:\+?51[\s-]?)?9\d{2}[\s-]?\d{3}[\s-]?\d{3}(?!\d)")),
    ("ruc", re.compile(r"(?<!\d)(?:10|15|17|20)\d{9}(?!\d)")),
    ("dni", re.compile(r"(?<!\d)\d{8}(?:[\s-]?\d)?(?!\d)")),
    ("number", re.compile(r"(?<!\d)\d{7,}(?!\d)")),
    ("address", re.compile(
        r"(?i)\b(?:calle|av\.?|avenida|jr\.?|jir[oó]n|pasaje|psje\.?|mz\.?|manzana|lote|urb\.?|urbanizaci[oó]n)"
        r"\s+[\w.#°º-]+(?:\s+(?!y\b|e\b|para\b|pero\b|quiero\b|necesito\b|donde\b|dónde\b)[\w.#°º-]+){0,4}")),
)
NAME_TRIGGER = re.compile(r"(?i)\b(?:me llamo|mi nombre es|se llama|llamad[oa]|nombre\s*:)\s+")
NAME_CAPITALIZED = re.compile(r"\b(?:[Ss]oy|[Hh]abla)\s+((?:[A-ZÁÉÍÓÚÑ][a-záéíóúñü]+)(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñü]+){1,3})")
# Words that end a name after a trigger such as "me llamo".
NAME_STOP = frozenset(
    "y e o u pero porque que quiero quisiera necesito tengo soy estoy vivo trabajo como cómo donde dónde cuando "
    "cuándo mi mis con de del para por a al en sin no si sí".split())


def _remove_triggered_names(text, found):
    out, position = [], 0
    for match in NAME_TRIGGER.finditer(text):
        if match.start() < position:
            continue
        words = re.finditer(r"[A-Za-zÁÉÍÓÚÑáéíóúñü'-]+", text[match.end():])
        end, count = match.end(), 0
        for word in words:
            gap = text[end:match.end() + word.start()]
            if count == 4 or word.group().lower() in NAME_STOP or gap.strip(" "):
                break
            end, count = match.end() + word.end(), count + 1
        if count:
            out.append(text[position:match.end()] + PLACEHOLDERS["name"])
            position = end
            found.add("name")
    out.append(text[position:])
    return "".join(out)


def redact(text):
    """Return (clean_text, sorted list of removed identifier types)."""
    found = set()
    for label, pattern in PATTERNS:
        text, count = pattern.subn(PLACEHOLDERS[label], text)
        if count:
            found.add(label)
    text = _remove_triggered_names(text, found)
    text, count = NAME_CAPITALIZED.subn(lambda m: m.group(0)[:m.start(1) - m.start(0)] + PLACEHOLDERS["name"], text)
    if count:
        found.add("name")
    return " ".join(text.split()), sorted(found)
