"""Check the harmonised table against INEI's published anaemia figures before any modelling.

Usage (from apps/anemia-predictor): python -m pipeline.validate
Indicator: children 6-35 months who slept in the household the night before, haemoglobin
measured, weighted. Published values (INEI, ENDES reports, WHO 2024 / RM 251-2024-MINSA method):
2024 national 35.3 %, Arequipa 43.9 %, Puno 53.1 %; 2025 national 34.9 %, Arequipa 40.4 %, Puno 56.1 %.
"""
import json
from pathlib import Path

import pandas as pd

APP = Path(__file__).resolve().parents[1]
CHILDREN = APP / "data" / "processed" / "children.csv"
OUTPUT = APP / "pipeline" / "results" / "validation.json"

PUBLISHED = {
    (2024, "Perú"): 35.3, (2024, "Arequipa"): 43.9, (2024, "Puno"): 53.1,
    (2025, "Perú"): 34.9, (2025, "Arequipa"): 40.4, (2025, "Puno"): 56.1,
}


def indicator_rows(children):
    return children[children["de_facto"] & children["age_months"].between(6, 35) & children["anaemia"].notna()]


def weighted_rate(frame, flag):
    return round(100 * (frame[flag] * frame["weight"]).sum() / frame["weight"].sum(), 1)


def main():
    children = pd.read_csv(CHILDREN)
    rows = indicator_rows(children).copy()
    rows["inei_anaemia_2024"] = rows["inei_level_2024"].isin([1, 2, 3]).astype(float)
    rows["inei_anaemia_2022"] = rows["inei_level_2022"].isin([1, 2, 3]).astype(float)
    report = {"indicator": "children 6-35 months, de facto, haemoglobin measured, weighted", "years": {}}
    for year, group in rows.groupby("year"):
        entry = {"n": int(len(group)), "ours_who_2024": weighted_rate(group, "anaemia"),
                 "inei_variable_rm_363_2022": weighted_rate(group, "inei_anaemia_2022")}
        has_new = group["inei_level_2024"].notna().any()
        if has_new:
            entry["inei_variable_who_2024"] = weighted_rate(group, "inei_anaemia_2024")
            entry["agreement_with_inei_variable"] = round(float((group["anaemia"] == group["inei_anaemia_2024"]).mean()), 4)
        for area in ("Perú", "Arequipa", "Puno"):
            subset = group if area == "Perú" else group[group["department"] == area]
            published = PUBLISHED.get((year, area))
            if published is not None:
                entry.setdefault("published", {})[area] = {"published": published, "ours": weighted_rate(subset, "anaemia"),
                                                           "n": int(len(subset))}
        report["years"][str(year)] = entry
        print(year, json.dumps(entry, ensure_ascii=False))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
