"""Train and evaluate anaemia risk models on ENDES with temporal validation.

Usage (from apps/anemia-predictor): python -m pipeline.train
Development: train on 2020-2023, evaluate once on 2024-2025 (newest data, never used for fitting).
All metrics use survey weights. "Within department" metrics rank children only against others in
their own department: that is what a regional health network would do, and it removes the easy
gains from geography that any department-level targeting already has.
Writes aggregated results only: pipeline/results/model_report.json and scorecard.json (points table).
"""
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score

from pipeline.features import REGISTRY, VARIABLES, VISIT, bands, design

APP = Path(__file__).resolve().parents[1]
CHILDREN = APP / "data" / "processed" / "children.csv"
REPORT = APP / "pipeline" / "results" / "model_report.json"
SCORECARD = APP / "scorecard.json"
TRAIN_YEARS, TEST_YEARS = (2020, 2021, 2022, 2023), (2024, 2025)
CAPACITIES = (0.1, 0.2, 0.3, 0.5)
POINT = 0.2  # one point = 0.2 log-odds (odds ratio ~1.22)
MIN_N, MIN_CASES = 100, 20
BOOTSTRAP = 200
SEED = 2027


def load():
    children = pd.read_csv(CHILDREN)
    rows = children[children["de_facto"] & children["age_months"].between(6, 35) & children["anaemia"].notna()].copy()
    if rows["natural_region"].isna().any():
        raise ValueError("children without natural region")
    rows["anaemia"] = rows["anaemia"].astype(int)
    return rows.reset_index(drop=True)


def normalised(weights):
    return weights / weights.mean()


def fit_logistic(matrix, labels, weights):
    model = LogisticRegression(C=1.0, max_iter=5000)  # mild L2
    model.fit(matrix, labels, sample_weight=normalised(weights))
    return model


def recall_at(scores, labels, weights, capacity, groups=None):
    """Share of (weighted) anaemic children found when visiting the top `capacity` share of each group.

    Ties (e.g. equal points) are broken at random with a fixed seed, never by another model's score.
    """
    frame = pd.DataFrame({"score": np.asarray(scores, dtype=float), "y": np.asarray(labels, dtype=float),
                          "w": np.asarray(weights, dtype=float), "g": 0 if groups is None else np.asarray(groups)})
    frame["tie"] = np.random.default_rng(SEED).random(len(frame))
    frame = frame.sort_values(["g", "score", "tie"], ascending=[True, False, True])
    taken = frame.groupby("g")["w"].cumsum() <= capacity * frame.groupby("g")["w"].transform("sum")
    cases = frame["y"] * frame["w"]
    return float(cases[taken].sum() / cases.sum())


def within_auc(scores, labels, weights, groups):
    """Weighted mean of per-department AUCs (weights = department population)."""
    frame = pd.DataFrame({"score": scores, "y": labels, "w": weights, "g": groups})
    values, sizes = [], []
    for _, group in frame.groupby("g"):
        if group["y"].nunique() == 2:
            values.append(roc_auc_score(group["y"], group["score"], sample_weight=group["w"]))
            sizes.append(group["w"].sum())
    return float(np.average(values, weights=sizes))


def calibration(probabilities, labels, weights):
    clipped = np.clip(np.asarray(probabilities, dtype=float), 1e-6, 1 - 1e-6)
    logit = np.log(clipped / (1 - clipped))
    slope = LogisticRegression(C=np.inf, max_iter=1000).fit(logit.reshape(-1, 1), labels, sample_weight=normalised(weights))
    return {
        "observed": round(float(np.average(labels, weights=weights)), 4),
        "predicted": round(float(np.average(probabilities, weights=weights)), 4),
        "slope": round(float(slope.coef_[0][0]), 3),
    }


def metrics(scores, labels, weights, departments, probabilities=None):
    result = {
        "auc": roc_auc_score(labels, scores, sample_weight=weights),
        "auc_within_department": within_auc(scores, labels, weights, departments),
        "auprc": average_precision_score(labels, scores, sample_weight=weights),
    }
    for capacity in CAPACITIES:
        result[f"recall_at_{int(capacity * 100)}"] = recall_at(scores, labels, weights, capacity)
        result[f"recall_at_{int(capacity * 100)}_within_department"] = recall_at(scores, labels, weights, capacity, departments)
    if probabilities is not None:
        result["brier"] = brier_score_loss(labels, probabilities, sample_weight=weights)
        result["calibration"] = calibration(probabilities, labels, weights)
    return {key: (round(value, 4) if isinstance(value, float) else value) for key, value in result.items()}


def bootstrap(test, columns, seed=SEED):
    """Cluster bootstrap (survey clusters resampled) for the key metrics of several score columns."""
    rng = np.random.default_rng(seed)
    clusters = test["cluster"].unique()
    index = test.groupby("cluster").indices
    draws = {name: {"auc": [], "auc_within_department": [], "recall_at_30_within_department": []} for name in columns}
    for _ in range(BOOTSTRAP):
        sample = np.concatenate([index[c] for c in rng.choice(clusters, size=len(clusters), replace=True)])
        part = test.iloc[sample]
        for name in columns:
            draws[name]["auc"].append(roc_auc_score(part["anaemia"], part[name], sample_weight=part["weight"]))
            draws[name]["auc_within_department"].append(within_auc(part[name], part["anaemia"], part["weight"], part["department"]))
            draws[name]["recall_at_30_within_department"].append(
                recall_at(part[name], part["anaemia"], part["weight"], 0.3, part["department"]))
    return {name: {metric: [round(float(np.percentile(values, 2.5)), 4), round(float(np.percentile(values, 97.5)), 4)]
                   for metric, values in by_metric.items()} for name, by_metric in draws.items()}


def scorecard(model, columns, train_x, train, test_x):
    """Turn logistic coefficients into non-negative integer points per category."""
    coefficients = dict(zip(columns, model.coef_[0]))
    table = {}
    for name in VISIT:
        betas = {category: (0.0 if index == 0 else coefficients[f"{name}={category}"])
                 for index, category in enumerate(VARIABLES[name])}
        floor = min(betas.values())
        table[name] = {category: int(round((beta - floor) / POINT)) for category, beta in betas.items()}

    def points(frame):
        return sum(frame[name].map(table[name]) for name in VISIT)

    train_points, test_points = points(train_x), points(test_x)
    link = LogisticRegression(C=np.inf, max_iter=1000).fit(
        train_points.to_frame(), train["anaemia"], sample_weight=normalised(train["weight"]))
    intercept, slope = float(link.intercept_[0]), float(link.coef_[0][0])
    # Priority tiers from the training distribution: top 20 % high, next 30 % medium, rest routine.
    high = float(np.quantile(train_points, 0.8))
    medium = float(np.quantile(train_points, 0.5))
    tiers = {"high": math.ceil(high), "medium": math.ceil(medium)}
    max_points = int(sum(max(values.values()) for values in table.values()))
    risk = {str(p): round(1 / (1 + math.exp(-(intercept + slope * p))), 4) for p in range(max_points + 1)}
    return table, train_points, test_points, {"intercept": round(intercept, 5), "slope": round(slope, 5)}, tiers, risk


def tier_summary(points, labels, weights, tiers):
    tier = np.where(points >= tiers["high"], "high", np.where(points >= tiers["medium"], "medium", "routine"))
    frame = pd.DataFrame({"tier": tier, "y": labels.to_numpy(), "w": weights.to_numpy()})
    cases = (frame["y"] * frame["w"]).sum()
    out = {}
    for name in ("high", "medium", "routine"):
        part = frame[frame["tier"] == name]
        out[name] = {"share_of_children": round(float(part["w"].sum() / frame["w"].sum()), 4),
                     "prevalence": round(float(np.average(part["y"], weights=part["w"])), 4),
                     "share_of_anaemia_cases": round(float((part["y"] * part["w"]).sum() / cases), 4),
                     "n": int(len(part))}
    return out


def subgroups(test, column):
    groups = {
        "year 2024": test["year"] == 2024, "year 2025": test["year"] == 2025,
        "urban": test["rural"] == 0, "rural": test["rural"] == 1,
        **{f"region {name}": test["natural_region"] == name for name in VARIABLES["natural_region"]},
        **{f"age {band}": test["age_band"] == band for band in VARIABLES["age_band"]},
        "Arequipa": test["department"] == "Arequipa", "Puno": test["department"] == "Puno",
    }
    out = {}
    for name, mask in groups.items():
        part = test[mask]
        if len(part) < MIN_N or part["anaemia"].sum() < MIN_CASES or part["anaemia"].nunique() < 2:
            out[name] = {"suppressed": True}
            continue
        out[name] = {"n": int(len(part)), "prevalence": round(float(np.average(part["anaemia"], weights=part["weight"])), 4),
                     "auc": round(float(roc_auc_score(part["anaemia"], part[column], sample_weight=part["weight"])), 4),
                     "recall_at_30": round(float(recall_at(part[column], part["anaemia"], part["weight"], 0.3)), 4)}
    return out


def main():
    rows = load()
    x = bands(rows)
    rows = pd.concat([rows, x.add_prefix("band_")], axis=1)
    rows["age_band"] = x["age_band"]
    train_mask, test_mask = rows["year"].isin(TRAIN_YEARS), rows["year"].isin(TEST_YEARS)
    train, test = rows[train_mask].copy(), rows[test_mask].copy()
    train_x, test_x = x[train_mask], x[test_mask]

    models, report = {}, {"population": "children 6-35 months, de facto, haemoglobin measured (ENDES)",
                          "label": "anaemia, WHO 2024 / RM 251-2024-MINSA, reproduces INEI HC57A",
                          "train_years": list(TRAIN_YEARS), "test_years": list(TEST_YEARS),
                          "n_train": int(len(train)), "n_test": int(len(test)),
                          "prevalence_train": round(float(np.average(train["anaemia"], weights=train["weight"])), 4),
                          "prevalence_test": round(float(np.average(test["anaemia"], weights=test["weight"])), 4),
                          "models": {}}

    # Logistic models on the two feature sets, plus department as a fixed effect.
    department_dummies = lambda frame: pd.get_dummies(frame["department"], prefix="department", dtype=float).drop(columns="department_Lima", errors="ignore")
    designs = {
        "logistic_registry": (design(train_x, REGISTRY), design(test_x, REGISTRY)),
        "logistic_visit": (design(train_x, VISIT), design(test_x, VISIT)),
    }
    train_dep, test_dep = department_dummies(train), department_dummies(test).reindex(columns=department_dummies(train).columns, fill_value=0.0)
    designs["logistic_visit_department"] = (pd.concat([designs["logistic_visit"][0], train_dep], axis=1),
                                            pd.concat([designs["logistic_visit"][1], test_dep], axis=1))
    for name, (train_matrix, test_matrix) in designs.items():
        model = fit_logistic(train_matrix, train["anaemia"], train["weight"])
        models[name] = (model, list(train_matrix.columns))
        test[name] = model.predict_proba(test_matrix)[:, 1]
        report["models"][name] = metrics(test[name], test["anaemia"], test["weight"], test["department"], test[name])

    # Gradient boosting challenger on raw values (non-linear, interactions) with more variables than the points table.
    raw = ["age_months", "female", "altitude_m", "rural", "birth_order", "haz", "whz", "household_size", "under5_in_household",
           "piped_water", "flush_toilet", "electricity", "earth_floor", "solid_fuel"]
    def boosting_matrix(frame):
        matrix = frame[raw].copy()
        matrix["mother_education"] = frame["mother_education"].map({"none": 0, "primary": 1, "secondary": 2, "higher": 3})
        matrix["region"] = frame["natural_region"].map({name: i for i, name in enumerate(VARIABLES["natural_region"])})
        matrix["department"] = frame["department"].astype("category").cat.codes
        return matrix
    booster = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=80,
                                             l2_regularization=1.0, categorical_features=["region", "department"], random_state=SEED)
    booster.fit(boosting_matrix(train), train["anaemia"], sample_weight=normalised(train["weight"]))
    test["boosting"] = booster.predict_proba(boosting_matrix(test))[:, 1]
    report["models"]["boosting"] = metrics(test["boosting"], test["anaemia"], test["weight"], test["department"], test["boosting"])

    # Baselines: what a programme can do without a model.
    rates = train.groupby("department").apply(lambda g: np.average(g["anaemia"], weights=g["weight"]), include_groups=False)
    test["baseline_department"] = test["department"].map(rates)
    test["baseline_younger_first"] = -test["age_months"] + 1e-6 * test["altitude_m"]
    test["baseline_altitude"] = test["altitude_m"]
    test["baseline_random"] = np.random.default_rng(SEED).random(len(test))
    for name in ("baseline_department", "baseline_younger_first", "baseline_altitude", "baseline_random"):
        report["models"][name] = metrics(test[name], test["anaemia"], test["weight"], test["department"],
                                         test[name] if name == "baseline_department" else None)

    # Points table from the "visit" logistic model.
    model, columns = models["logistic_visit"]
    table, train_points, test_points, link, tiers, risk = scorecard(model, columns, train_x, train, test_x)
    test["points"] = test_points
    points_probability = 1 / (1 + np.exp(-(link["intercept"] + link["slope"] * test_points)))
    report["models"]["points_table"] = metrics(test["points"], test["anaemia"], test["weight"], test["department"], points_probability)
    # Same scores against moderate or severe anaemia only (WHO 2024: < 9.5 g/dL at 6-23 m, < 10.0 g/dL at 24-59 m).
    test["moderate_severe"] = (test["hb_adjusted"] < np.where(test["age_months"] < 24, 9.5, 10.0)).astype(int)
    score_columns = {name: ("points" if name == "points_table" else name) for name in report["models"]}
    report["auc_moderate_or_severe"] = {
        name: round(float(roc_auc_score(test["moderate_severe"], test[column], sample_weight=test["weight"])), 4)
        for name, column in score_columns.items()}
    report["prevalence_moderate_or_severe_test"] = round(float(np.average(test["moderate_severe"], weights=test["weight"])), 4)
    report["tiers_test"] = tier_summary(test_points, test["anaemia"], test["weight"], tiers)
    report["subgroups_points_table"] = subgroups(test, "points")
    for name, values in report["models"].items():
        print(f"{name:28s} auc={values['auc']:.3f} within={values['auc_within_department']:.3f} "
              f"r30={values['recall_at_30']:.3f} r30w={values['recall_at_30_within_department']:.3f} "
              f"cal={values.get('calibration', {}).get('predicted', float('nan')):.3f}/{values.get('calibration', {}).get('observed', float('nan')):.3f}",
              flush=True)
    report["bootstrap_95ci"] = bootstrap(test, ["points", "logistic_visit_department", "boosting", "baseline_department"])
    report["odds_ratios_logistic_visit"] = {column: round(float(math.exp(beta)), 3) for column, beta in zip(columns, model.coef_[0])}
    # Kept for transparency only: calibrated on 2020-2023 it under-predicts 2024-2025 prevalence, so the web
    # shows the prevalence observed per tier instead of these probabilities.
    report["points_link_train"] = {**link, "risk_by_points": risk}

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    SCORECARD.write_text(json.dumps({
        "version": "hemoandes-points-v1",
        "trained_on": "ENDES 2020-2023 (INEI), children 6-35 months, survey-weighted logistic regression",
        "validated_on": "ENDES 2024-2025, never used for fitting",
        "point_log_odds": POINT,
        "points": table,
        "tiers": tiers,
        "tiers_validation": report["tiers_test"],
        "metrics_validation": {key: report["models"]["points_table"][key] for key in ("auc", "auc_within_department", "recall_at_30", "recall_at_30_within_department")},
        "baselines_validation": {name: {"auc": report["models"][name]["auc"], "recall_at_30": report["models"][name]["recall_at_30"]}
                                 for name in ("baseline_department", "baseline_younger_first", "baseline_random")},
    }, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report["tiers_test"], indent=1))
    print(json.dumps(report["bootstrap_95ci"], indent=1))
    print(json.dumps(table))


if __name__ == "__main__":
    main()
