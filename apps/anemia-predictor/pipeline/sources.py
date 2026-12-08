"""Public ENDES microdata sources (INEI). Catalogue read from proyectos.inei.gob.pe/microdatos on 2026-12-08.

Each year has a survey code; modules: household characteristics (RECH0, RECH1), dwelling (RECH23)
and weight/height/anaemia (RECH6). Microdata are anonymised public files; they stay in data/
(ignored by Git) and are never committed or served.

Scope: 2020-2025. Since 2020 the modules share one structure (codes 1629/1630/1638) and are
published as CSV. 2018-2019 exist only as SPSS/DBF under other module codes (64/65/74) and are
left out rather than harmonised by hand.
"""

DOWNLOAD_URL = "https://proyectos.inei.gob.pe/iinei/srienaho/descarga/CSV/{survey}-Modulo{module}.zip"
PORTAL = "https://proyectos.inei.gob.pe/microdatos/"

# year: (survey code, household module, dwelling module, anaemia module)
SURVEYS = {
    2020: (739, 1629, 1630, 1638),
    2021: (760, 1629, 1630, 1638),
    2022: (786, 1629, 1630, 1638),
    2023: (910, 1629, 1630, 1638),
    2024: (968, 1629, 1630, 1638),
    2025: (1038, 1629, 1630, 1638),
}
MODULE_ROLES = ("household", "dwelling", "anaemia")


def modules(year):
    survey, *codes = SURVEYS[year]
    return [(role, survey, code, DOWNLOAD_URL.format(survey=survey, module=code)) for role, code in zip(MODULE_ROLES, codes)]
