"""Build one harmonised table of children 0-59 months from the downloaded ENDES modules.

Usage (from apps/anemia-predictor): python -m pipeline.build
Reads data/raw/<year>/..., writes data/processed/children.csv (ignored by Git). Coordinates,
village names and district codes are never read, so they cannot leak into any output.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from pipeline.anaemia import altitude_adjustment, threshold
from pipeline.sources import SURVEYS

APP = Path(__file__).resolve().parents[1]
RAW = APP / "data" / "raw"
PROCESSED = APP / "data" / "processed"

CHILD = ["HHID", "HC0", "HC1", "HC27", "HC53", "HC55", "HC57", "HC57A", "HC60", "HC61", "HC64", "HC70", "HC72", "HV005A"]
MEMBER = ["HHID", "HVIDX", "HV103"]
HOUSEHOLD = ["HHID", "HV001", "HV005", "HV009", "HV014", "HV022", "HV024", "HV025", "HV040"]
DWELLING = ["HHID", "HV201", "HV205", "HV206", "HV213", "HV226", "HV270", "SHREGION"]

DEPARTMENTS = {
    1: "Amazonas", 2: "Áncash", 3: "Apurímac", 4: "Arequipa", 5: "Ayacucho", 6: "Cajamarca", 7: "Callao",
    8: "Cusco", 9: "Huancavelica", 10: "Huánuco", 11: "Ica", 12: "Junín", 13: "La Libertad", 14: "Lambayeque",
    15: "Lima", 16: "Loreto", 17: "Madre de Dios", 18: "Moquegua", 19: "Pasco", 20: "Piura", 21: "Puno",
    22: "San Martín", 23: "Tacna", 24: "Tumbes", 25: "Ucayali",
}


def read(year, module, prefix, columns):
    """Read one ENDES CSV keeping only the columns we need (missing ones become NaN)."""
    path = next((RAW / str(year) / str(module)).glob(f"{prefix}*.csv"))
    with open(path, encoding="utf-8-sig", errors="replace") as handle:
        sep = ";" if handle.readline().count(";") > 1 else ","
    # Some files mix UTF-8 and Latin-1 in free-text columns we never use; replace undecodable bytes.
    frame = pd.read_csv(path, sep=sep, encoding="utf-8-sig", encoding_errors="replace", dtype=str, keep_default_na=False,
                        usecols=lambda name: name.strip().upper() in columns)
    frame.columns = [name.strip().upper() for name in frame.columns]
    frame = frame.apply(lambda column: column.str.strip())
    for name in columns:
        if name not in frame:
            frame[name] = ""
    numeric = [name for name in columns if name != "HHID"]
    frame[numeric] = frame[numeric].apply(pd.to_numeric, errors="coerce")
    return frame[columns]


def build_year(year):
    survey, household_module, dwelling_module, anaemia_module = SURVEYS[year]
    child = read(year, anaemia_module, "RECH6", CHILD)
    member = read(year, household_module, "RECH1", MEMBER)
    household = read(year, household_module, "RECH0", HOUSEHOLD)
    dwelling = read(year, dwelling_module, "RECH23", DWELLING)
    for frame, key in ((member, ["HHID", "HVIDX"]), (household, ["HHID"]), (dwelling, ["HHID"])):
        if frame.duplicated(key).any():
            raise ValueError(f"{year}: duplicated key {key}")
    rows = (child.merge(member, left_on=["HHID", "HC0"], right_on=["HHID", "HVIDX"], how="left", validate="1:1")
                 .merge(household, on="HHID", how="left", validate="m:1")
                 .merge(dwelling, on="HHID", how="left", validate="m:1"))
    if rows["HV005"].isna().any() or rows["HV103"].isna().any():
        raise ValueError(f"{year}: children without household or member record")
    rows.insert(0, "year", year)
    return rows


def label(frame):
    """WHO 2024 / NTS 213 anaemia label from raw haemoglobin and altitude; NaN when not measured."""
    hb = frame["HC53"].where((frame["HC55"] == 0) & frame["HC53"].between(20, 250))  # g/L
    adjustment = frame["HV040"].map(lambda metres: altitude_adjustment(metres) if pd.notna(metres) else np.nan)
    adjusted = hb - adjustment
    cutoff = frame["HC1"].map(lambda months: threshold(months) if pd.notna(months) else np.nan)
    return adjusted / 10, (adjusted < cutoff).astype(float).where(adjusted.notna())


def tidy(rows):
    out = pd.DataFrame({
        "year": rows["year"],
        "cluster": rows["year"].astype(str) + "-" + rows["HV001"].astype("Int64").astype(str),
        "stratum": rows["year"].astype(str) + "-" + rows["HV022"].astype("Int64").astype(str),
        # INEI publishes 2020 biomarkers with a special weight (fieldwork was interrupted by COVID-19).
        "weight": rows["HV005A"].fillna(rows["HV005"]) / 1e6,
        "de_facto": rows["HV103"] == 1,
        "age_months": rows["HC1"],
        "female": (rows["HC27"] == 2).astype(int),
        "department": rows["HV024"].map(DEPARTMENTS),
        "natural_region": rows["SHREGION"].map({1: "Lima Metropolitana", 2: "Resto Costa", 3: "Sierra", 4: "Selva"}),
        "rural": (rows["HV025"] == 2).astype(int),
        "altitude_m": rows["HV040"],
        "mother_education": rows["HC61"].map({0: "none", 1: "primary", 2: "secondary", 3: "higher"}).fillna("unknown"),
        "birth_order": rows["HC64"].where(rows["HC64"].between(1, 20)),
        "haz": (rows["HC70"] / 100).where(rows["HC70"].between(-600, 600)),
        "whz": (rows["HC72"] / 100).where(rows["HC72"].between(-500, 500)),
        "household_size": rows["HV009"],
        "under5_in_household": rows["HV014"],
        "piped_water": rows["HV201"].isin([11, 12, 13]).astype(int),
        "flush_toilet": rows["HV205"].isin([11, 12]).astype(int),
        "electricity": (rows["HV206"] == 1).astype(int),
        "earth_floor": (rows["HV213"] == 11).astype(int),
        "solid_fuel": rows["HV226"].isin([6, 7, 8, 9, 10, 11]).astype(int),
        "wealth_quintile": rows["HV270"],
        "inei_level_2024": rows["HC57A"].where(rows["HC57A"].between(1, 4)),
        "inei_level_2022": rows["HC57"].where(rows["HC57"].between(1, 4)),
    })
    out["hb_adjusted"], out["anaemia"] = label(rows)
    return out


def main():
    frames = [tidy(build_year(year)) for year in sorted(SURVEYS)]
    children = pd.concat(frames, ignore_index=True)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    children.to_csv(PROCESSED / "children.csv", index=False)
    summary = children.groupby("year").agg(children=("age_months", "size"), measured=("anaemia", "count"))
    print(summary.to_string())


if __name__ == "__main__":
    main()
