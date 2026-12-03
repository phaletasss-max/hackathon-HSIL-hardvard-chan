"""Curated official public navigation links, not a live facility directory."""
from datetime import date
from urllib.parse import urlsplit

CATALOG_VERSION = "2026-12-03-v1"
# Metadata records source discovery, not formal clinical/legal approval.
CATALOG = {
    "sis-status": {
        "publisher": "Seguro Integral de Salud",
        "title": "Consulta de aseguramiento y establecimiento asignado",
        "url": "https://www.gob.pe/97742-plataforma-conect-sis-servicio-de-consulta-en-linea",
        "scope": "Consulta de afiliación, estado y establecimiento asignado.",
    },
    "sis-home": {
        "publisher": "Seguro Integral de Salud",
        "title": "Portal institucional SIS",
        "url": "https://www.gob.pe/sis",
        "scope": "Orientación general; no documenta una cita o referencia específica.",
    },
    "essalud-online": {
        "publisher": "EsSalud",
        "title": "Consultas en línea",
        "url": "https://www.essalud.gob.pe/consultas-en-linea/",
        "scope": "Canales de solicitud de citas y acreditación.",
    },
    "essalud-home": {
        "publisher": "EsSalud",
        "title": "Portal institucional EsSalud",
        "url": "https://www.essalud.gob.pe/",
        "scope": "Orientación institucional general; referencia no verificada.",
    },
    "renipress": {
        "publisher": "SUSALUD / Plataforma del Estado Peruano",
        "title": "Consulta de establecimientos de salud",
        "url": "https://www.gob.pe/establecimientosdesalud",
        "scope": "Directorio público de establecimientos; no acredita cobertura, turnos ni disponibilidad.",
    },
    "susalud-home": {
        "publisher": "SUSALUD",
        "title": "Portal de orientación al usuario",
        "url": "https://www.gob.pe/susalud",
        "scope": "Orientación y derechos; no confirma cobertura o red de un seguro privado.",
    },
}
ROUTES = {
    "SIS": {"coverage": "sis-status", "appointment": "sis-home", "referral": "sis-home", "facility": "sis-status"},
    "EsSalud": {"coverage": "essalud-online", "appointment": "essalud-online", "referral": "essalud-home", "facility": "essalud-online"},
    "private": {"coverage": "susalud-home", "appointment": "susalud-home", "referral": "susalud-home", "facility": "renipress"},
}
DIRECT = {("SIS","coverage"),("SIS","facility"),("EsSalud","coverage"),("EsSalud","appointment"),("EsSalud","facility")}

def evidence(insurance, intent):
    key=ROUTES.get(insurance,{}).get(intent)
    if key is None:
        return []
    return [{
        "id":key, **CATALOG[key], "catalog_version":CATALOG_VERSION,
        "discovered_on":"2026-12-03", "review_status":"team_review_pending",
        "specificity":"service" if (insurance,intent) in DIRECT else "general_orientation",
        "district_verified":False, "availability_verified":False,
    }]

def public_catalog():
    return {"version":CATALOG_VERSION,"live":False,"team_review_complete":False,
            "sources":[{"id":k,**v,"discovered_on":"2026-12-03"} for k,v in CATALOG.items()]}
