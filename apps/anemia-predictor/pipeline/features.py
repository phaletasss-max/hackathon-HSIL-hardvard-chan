"""Risk factors known before a blood test, as categorical bands so the model can become a points table.

Two sets:
  registry  - fields a health post already holds (age, sex, place, mother's education, birth order);
  visit     - the points table: the registry items that carry weight plus what a CRED check or home
              visit observes (stunting, toilet, electricity, other young children).
Each variable lists its categories; the first one is the lowest-risk reference used for 0 points.
The web app reads the same definitions from scorecard.json, so labels live in one place.
"""
import pandas as pd

AGE = ("24-35", "18-23", "12-17", "6-11")
ALTITUDE = ("<500", "500-1999", ">=2000")
REGION = ("Lima Metropolitana", "Resto Costa", "Selva", "Sierra")
EDUCATION = ("higher", "secondary", "primary_or_less", "not_in_household")
ORDER = ("1-3", "4+")

VARIABLES = {
    "age_band": AGE,
    "female": ("1", "0"),
    "altitude_band": ALTITUDE,
    "natural_region": REGION,
    "rural": ("0", "1"),
    "mother_education": EDUCATION,
    "birth_order": ORDER,
    "stunting": ("no", "yes"),
    "piped_water": ("1", "0"),
    "flush_toilet": ("1", "0"),
    "electricity": ("1", "0"),
    "earth_floor": ("0", "1"),
    "solid_fuel": ("0", "1"),
    "young_siblings": ("0", "1+"),
}
REGISTRY = ["age_band", "female", "altitude_band", "natural_region", "rural", "mother_education", "birth_order"]
# Items whose training coefficients rounded to 0 points or reversed sign once altitude and region are
# known (rural, birth order, piped water, earth floor, solid fuel) are left out to keep the table short.
VISIT = ["age_band", "female", "altitude_band", "natural_region", "mother_education",
         "stunting", "flush_toilet", "electricity", "young_siblings"]


def bands(children):
    """Map the harmonised ENDES table to categorical bands (strings)."""
    age = pd.cut(children["age_months"], [5, 11, 17, 23, 35], labels=AGE[::-1]).astype(str)
    altitude = pd.cut(children["altitude_m"], [-1000, 499, 1999, 9000], labels=ALTITUDE).astype(str)
    # Missing birth order / height-for-age (a few %) are treated as the common category, as a form would.
    order = children["birth_order"].map(lambda value: "4+" if value >= 4 else "1-3")
    stunting = children["haz"].map(lambda value: "yes" if value < -2 else "no")
    return pd.DataFrame({
        "age_band": age,
        "female": children["female"].astype(int).astype(str),
        "altitude_band": altitude,
        "natural_region": children["natural_region"],
        "rural": children["rural"].astype(int).astype(str),
        # "unknown" in ENDES means the mother does not live in the household or was not interviewed.
        "mother_education": children["mother_education"].map({"higher": "higher", "secondary": "secondary", "primary": "primary_or_less",
                                                              "none": "primary_or_less", "unknown": "not_in_household"}),
        "birth_order": order,
        "stunting": stunting,
        "piped_water": children["piped_water"].astype(int).astype(str),
        "flush_toilet": children["flush_toilet"].astype(int).astype(str),
        "electricity": children["electricity"].astype(int).astype(str),
        "earth_floor": children["earth_floor"].astype(int).astype(str),
        "solid_fuel": children["solid_fuel"].astype(int).astype(str),
        # under-5 children in the household other than this child
        "young_siblings": (children["under5_in_household"].fillna(1) >= 2).map({True: "1+", False: "0"}),
    }, index=children.index)


def design(frame, variables):
    """One-hot matrix without the reference category of each variable."""
    columns = {}
    for name in variables:
        categories = VARIABLES[name]
        unknown = set(frame[name].unique()) - set(categories)
        if unknown:
            raise ValueError(f"{name}: unexpected categories {sorted(unknown)}")
        for category in categories[1:]:
            columns[f"{name}={category}"] = (frame[name] == category).astype(float)
    return pd.DataFrame(columns, index=frame.index)
