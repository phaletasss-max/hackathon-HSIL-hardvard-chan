"""Aggregated, public evidence produced offline by pipeline/ (no microdata is shipped).

Files: scorecard.json (points table), pipeline/results/validation.json (reproduction of INEI figures)
and pipeline/results/model_report.json (temporal validation). Loaded once at start-up.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INEI_REPORT = ("https://proyectos.inei.gob.pe/endes/2025/ppr/"
               "Informe_Indicadores_de_Resultados_de_los_Programas_Presupuestales_ENDES_2025.pdf#page=58")
MICRODATA = "https://proyectos.inei.gob.pe/microdatos/"
REPOSITORY = "https://github.com/phaletasss-max/hackathon-HSIL-hardvard-chan/tree/feature-anemia/apps/anemia-predictor"


def _load(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


SCORECARD = _load("scorecard.json")
VALIDATION = _load("pipeline/results/validation.json")
REPORT = _load("pipeline/results/model_report.json")

BASELINES = {
    "points_table": "Tabla HemoAndes",
    "baseline_younger_first": "Primero los más pequeños",
    "baseline_department": "Según la anemia del departamento",
    "baseline_random": "Al azar",
}
CAPACITIES = (10, 20, 30, 50)


def trend():
    """Harmonised national series (WHO 2024 method) by survey year."""
    return [{"year": int(year), "prevalence": entry["ours_who_2024"], "n": entry["n"],
             "inei_previous_method": entry["inei_variable_rm_363_2022"]}
            for year, entry in sorted(VALIDATION["years"].items())]


def reproduction():
    """Published INEI figures next to ours, for the years INEI used the WHO 2024 method."""
    rows = []
    for year, entry in sorted(VALIDATION["years"].items()):
        for area, values in entry.get("published", {}).items():
            rows.append({"year": int(year), "area": area, "published": values["published"], "ours": values["ours"]})
    return rows


def capture():
    """Share of anaemia cases found when visiting the top X % of children, per strategy (test years)."""
    models = REPORT["models"]
    return {key: {str(c): models[key][f"recall_at_{c}"] for c in CAPACITIES} for key in BASELINES}


def summary():
    points = REPORT["models"]["points_table"]
    ci = REPORT["bootstrap_95ci"]["points"]
    return {
        "population": "Niñas y niños de 6 a 35 meses que durmieron en el hogar, con hemoglobina medida (ENDES, INEI)",
        "label": "Anemia según OMS 2024 / RM 251-2024-MINSA, igual a la variable oficial del INEI",
        "train_years": REPORT["train_years"], "test_years": REPORT["test_years"],
        "n_train": REPORT["n_train"], "n_test": REPORT["n_test"],
        "prevalence_test": REPORT["prevalence_test"],
        "auc": points["auc"], "auc_ci95": ci["auc"],
        "auc_within_department": points["auc_within_department"], "auc_within_department_ci95": ci["auc_within_department"],
        "auc_moderate_or_severe": REPORT["auc_moderate_or_severe"]["points_table"],
        "auc_gradient_boosting": REPORT["models"]["boosting"]["auc"],
        "calibration": points["calibration"],
        "capture": capture(),
        "tiers": SCORECARD["tiers_validation"],
        "subgroups": REPORT["subgroups_points_table"],
        "trend": trend(),
        "reproduction": reproduction(),
        "sources": {"inei_report": INEI_REPORT, "microdata": MICRODATA, "repository": REPOSITORY},
    }
