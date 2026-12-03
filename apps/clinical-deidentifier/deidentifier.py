"""Illustrative regex redaction. Never guarantees anonymity."""
import re

RULES = {
    "NAME": r"(?im)^([ \t]*(?:nombre(?: del paciente)?|paciente)[ \t]*:[ \t]*)[^\r\n]+",
    "ADDRESS": r"(?im)^([ \t]*(?:direcci[oó]n|domicilio)[ \t]*:[ \t]*)[^\r\n]+",
    "EMAIL": r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
    "DATE": r"\b(?:\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}|\d{4}-\d{2}-\d{2})\b",
    "DNI": r"(?<!\d)\d{8}(?!\d)",
    "PHONE": r"(?<!\d)(?:\+?51[ -]?)?9\d{2}[ -]?\d{3}[ -]?\d{3}(?!\d)",
}

def redact(text: str) -> dict:
    if not isinstance(text, str) or not 1 <= len(text) <= 4000:
        raise ValueError("Expected 1–4000 characters of synthetic text")
    counts = {}
    for label, pattern in RULES.items():
        def replacement(m):
            return (m.group(1) if m.lastindex else "") + "[" + label + "]"
        text, count = re.subn(pattern, replacement, text)
        counts[label] = count
    return {"redacted_text": text, "report": {"counts": counts, "method": "regex-v0", "requires_human_review": True, "compliance_certified": False, "warning": "May miss unlabeled names, indirect identifiers and unexpected formats. Synthetic use only."}}
