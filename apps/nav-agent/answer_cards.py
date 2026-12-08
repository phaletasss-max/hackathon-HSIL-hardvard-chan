"""Official answer cards for the trained-model assistant.

Every card points to an official page that was fetched and read on DISCOVERED_ON. Texts paraphrase
those pages briefly; they are orientation, not eligibility decisions. Team review is pending.
"""
import re

from intent import normalize

CATALOG_VERSION = "assistant-2026-12-08-v1"
DISCOVERED_ON = "2026-12-08"
OFFICIAL_HOSTS = frozenset({"www.gob.pe", "www.essalud.gob.pe"})

CARDS = {
    # ¿Tengo seguro?
    "sis-consulta": ("SIS", "Consulta en línea Conect@SIS",
                     "Muestra si estás asegurado al SIS, el estado de tu afiliación y el centro de salud asignado. Escribes tu documento en la web oficial, no aquí.",
                     "https://www.gob.pe/97742-plataforma-conect-sis-servicio-de-consulta-en-linea", "13/08/2025"),
    "essalud-acreditacion": ("EsSalud", "Consulta de acreditación «Dónde me atiendo»",
                             "Con tu número de documento muestra la vigencia de tu seguro EsSalud y dónde te corresponde atenderte.",
                             "https://www.gob.pe/47765-consultar-donde-atenderte-en-essalud", "02/01/2024"),
    "susalud-resuelve": ("SUSALUD", "Conocer si cuentas con un seguro de salud",
                         "Consulta que abarca SIS, EsSalud, Fuerzas Armadas, Policía y seguros privados. Puede pedirte crear un usuario.",
                         "https://www.gob.pe/10192-conocer-si-cuentas-con-un-seguro-de-salud-resuelve", "08/09/2020"),
    # ¿Cómo me aseguro?
    "sis-para-todos": ("SIS", "SIS Para Todos",
                       "Para quien vive en el Perú y no tiene otro seguro, sin importar su condición socioeconómica. Sin costo; en línea, por app o en oficinas del SIS con tu documento. La página indica que el plan complementario está vigente hasta el 31/12/2026: confirma en la fuente.",
                       "https://www.gob.pe/8970-afiliarte-al-sis-para-todos", "22/09/2026"),
    "sis-gratuito": ("SIS", "SIS Gratuito",
                     "Para personas sin seguro registradas en el Sisfoh en pobreza o pobreza extrema; por norma también gestantes y menores de cinco años, entre otros. Requisito: DNI o carné de extranjería.",
                     "https://www.gob.pe/133-afiliarte-al-sis-gratuito", "22/09/2026"),
    "sis-independiente": ("SIS", "SIS Independiente",
                          "Para personas y familias sin otro seguro que pueden pagar un aporte mensual. Afiliación presencial o virtual.",
                          "https://www.gob.pe/172-sis-independiente", "22/10/2024"),
    "sis-emprendedor": ("SIS", "SIS Emprendedor",
                        "Para contribuyentes del Nuevo RUS (categorías 1 o 2) sin trabajadores dependientes. La afiliación es automática tras tres pagos consecutivos a la SUNAT.",
                        "https://www.gob.pe/152-sis-emprendedor", "22/10/2024"),
    "essalud-regular": ("EsSalud", "Seguro Regular (trabajadores en planilla)",
                        "Si trabajas con un empleador, este debe registrarte y declararte cada mes; el aporte lo paga el empleador.",
                        "https://www.gob.pe/199-seguro-regular-seguro", "05/08/2026"),
    "essalud-potestativo": ("EsSalud", "+Salud Seguro Potestativo — nuevas afiliaciones suspendidas",
                            "Según gob.pe, las nuevas afiliaciones están suspendidas hasta el 31/12/2027. Quienes ya tienen un contrato activo lo mantienen.",
                            "https://www.gob.pe/117051-seguro-potestativo-de-essalud-salud-afiliacion-individual-suspendido-hasta-el-31-12-2027", "23/09/2026"),
    # ¿Dónde me atiendo?
    "directorio-establecimientos": ("SUSALUD / Plataforma del Estado", "Directorio de Establecimientos de Salud",
                                    "Busca hospitales, clínicas y centros públicos y privados por región, provincia y distrito. Fuente: Renipress de SUSALUD. No indica qué seguro acepta cada uno.",
                                    "https://www.gob.pe/establecimientosdesalud", None),
    "sis-buscador": ("SIS", "Buscador de establecimientos del SIS",
                     "Busca establecimientos por departamento, provincia, distrito y tipo (centro de salud, hospital, instituto).",
                     "https://www.gob.pe/46299", "03/01/2024"),
    # Citas y referencias: canales generales ya catalogados en source_registry (2026-12-03).
    "sis-portal": ("SIS", "Portal institucional del SIS",
                   "Orientación general del SIS. Las citas y referencias se gestionan con tu establecimiento asignado.",
                   "https://www.gob.pe/sis", None),
    "essalud-consultas": ("EsSalud", "Consultas en línea de EsSalud",
                          "Canales oficiales de EsSalud para solicitar citas y consultar acreditación.",
                          "https://www.essalud.gob.pe/consultas-en-linea/", None),
    "essalud-portal": ("EsSalud", "Portal institucional de EsSalud",
                       "Orientación institucional general; el procedimiento de referencia lo inicia tu establecimiento.",
                       "https://www.essalud.gob.pe/", None),
    "susalud-portal": ("SUSALUD", "Orientación al usuario de SUSALUD",
                       "Derechos y orientación para usuarios de cualquier seguro, incluidos los privados.",
                       "https://www.gob.pe/susalud", None),
}

ROUTES = {
    "coverage": {"SIS": ["sis-consulta"], "EsSalud": ["essalud-acreditacion"], "private": ["susalud-resuelve"],
                 "unknown": ["sis-consulta", "essalud-acreditacion", "susalud-resuelve"]},
    "facility": {"SIS": ["sis-consulta", "sis-buscador", "directorio-establecimientos"],
                 "EsSalud": ["essalud-acreditacion", "directorio-establecimientos"],
                 "private": ["directorio-establecimientos", "susalud-portal"],
                 "unknown": ["directorio-establecimientos", "sis-buscador", "essalud-acreditacion"]},
    "appointment": {"SIS": ["sis-consulta", "sis-portal"], "EsSalud": ["essalud-consultas"], "private": ["susalud-portal"],
                    "unknown": ["essalud-consultas", "sis-portal"]},
    "referral": {"SIS": ["sis-portal"], "EsSalud": ["essalud-portal"], "private": ["susalud-portal"],
                 "unknown": ["sis-portal", "essalud-portal"]},
}
SELF_EMPLOYED = re.compile(r"\b(?:independiente\w*|por mi cuenta|emprend\w*|rus|nrus|negocio|informal|sin contrato|no estoy en planilla)\b")
EMPLOYED = re.compile(r"\b(?:planilla|empleador|mi jefe|mi empresa|mi chamba me|me contrataron|trabajo formal)\b")

MESSAGES = {
    "coverage": ("¿Tengo seguro?", "Puedes comprobarlo tú mismo en la consulta oficial. RutaSana no ve ni guarda tu documento."),
    "enroll": ("¿Cómo me aseguro?", "Estas son las vías oficiales que encajan con tu pregunta. Revisa los requisitos en la fuente: RutaSana no decide si calificas."),
    "facility": ("¿Dónde me atiendo?", "Busca en los directorios oficiales. Confirma horarios y atención con tu seguro antes de ir."),
    "appointment": ("Pedir una cita", "Solicita la cita por los canales oficiales de tu seguro o en tu establecimiento. RutaSana no reserva citas."),
    "referral": ("Referencia o derivación", "La referencia la inicia el establecimiento donde te atienden. Consulta el procedimiento oficial de tu seguro."),
}
STEPS = {
    "coverage": ["Abre la consulta oficial de tu seguro.", "Escribe allí tu documento (no en RutaSana).", "Revisa vigencia y establecimiento asignado."],
    "enroll": ["Elige la vía que corresponde a tu situación.", "Revisa los requisitos en la página oficial.", "Afíliate en línea o en una oficina con tu documento."],
    "facility": ["Busca por región, provincia y distrito.", "Verifica que el establecimiento atienda con tu seguro.", "Confirma el horario antes de ir."],
    "appointment": ["Identifica tu establecimiento asignado.", "Usa el canal oficial de citas de tu seguro.", "Lleva tu documento el día de la cita."],
    "referral": ["Pide la referencia al médico que te atiende.", "Confirma a qué establecimiento te refieren.", "Revisa la vigencia de la referencia."],
}


def card(card_id):
    publisher, title, detail, url, updated = CARDS[card_id]
    return {"id": card_id, "publisher": publisher, "title": title, "detail": detail, "url": url,
            "page_updated": updated, "discovered_on": DISCOVERED_ON, "catalog_version": CATALOG_VERSION,
            "review_status": "team_review_pending"}


def enroll_route(text, insurer):
    norm = normalize(text)
    if SELF_EMPLOYED.search(norm):
        ids = ["sis-independiente", "sis-emprendedor", "sis-para-todos", "essalud-potestativo"]
    elif EMPLOYED.search(norm) or insurer == "EsSalud":
        ids = ["essalud-regular", "sis-para-todos", "essalud-potestativo"]
    elif insurer == "private":
        ids = ["susalud-portal", "sis-para-todos"]
    else:
        ids = ["sis-para-todos", "sis-gratuito", "sis-independiente", "essalud-regular"]
    return ids


def options(intent, insurer, text=""):
    ids = enroll_route(text, insurer) if intent == "enroll" else ROUTES[intent][insurer]
    return [card(i) for i in ids]
