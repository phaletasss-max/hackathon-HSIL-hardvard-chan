from intent import normalize
import trained_model as tm
from evaluate_external import KNOWN


def test_corpus_is_valid_synthetic_and_balanced():
    sizes = {}
    for name in tm.FILES:
        rows = tm.load(name)
        labels = {label for _, label in rows}
        assert labels == set(tm.LABELS)
        sizes[name] = len(rows)
    assert sizes == {"train": 275, "calibration": 72, "heldout": 120}


def test_splits_do_not_overlap_each_other_or_frozen_sets():
    seen = {}
    for name in tm.FILES:
        for text, _ in tm.load(name):
            norm = normalize(text)
            assert norm not in seen, f"{text!r} repeated in {name} and {seen.get(norm)}"
            assert norm not in KNOWN, f"{text!r} copies a frozen smoke/challenge/reference phrase"
            seen[norm] = name


def test_corpus_has_no_identifiers():
    import re
    pattern = re.compile(r"\d{7,}|@|\b9\d{8}\b")
    for name in tm.FILES:
        for text, _ in tm.load(name):
            assert not pattern.search(text)


def test_training_is_deterministic():
    rows = tm.load("train")
    a, b = tm.SoftmaxModel(rows), tm.SoftmaxModel(rows)
    assert a.weights == b.weights and a.bias == b.bias


def test_threshold_comes_from_calibration_and_is_bounded():
    model = tm.get_model()
    fresh = tm.SoftmaxModel(tm.load("train"))
    assert fresh.calibrate(tm.load("calibration")) == model.threshold
    assert tm.MIN_THRESHOLD <= model.threshold <= tm.MAX_THRESHOLD


def test_abstains_on_empty_and_unknown_text():
    model = tm.get_model()
    for text in ("", "xyz qqq", "!!!"):
        assert model.predict(text)["intent"] == "abstain"


def test_report_is_computed_honestly():
    data = tm.report()
    assert data["independent_validation"] is False
    held = data["heldout"]
    assert held["n"] == 120 and held["in_scope"] == 100 and held["outside"] == 20
    assert held["intent_accuracy"] == held["correct_in_scope"] / 100
    assert sum(row["n"] for row in held["confusion"]) == 120
    # The previous engine has no enroll intent; the comparison must show it, not hide it.
    assert data["baselines_on_heldout"]["retrieval_v1"]["per_intent"]["enroll"]["correct"] == 0


def test_regression_gate_for_retraining():
    """Learning loop gate: a retrained model must not fall below these floors on the dev held-out set."""
    held = tm.report()["heldout"]
    assert held["intent_accuracy"] >= 0.85
    assert held["outside_abstention"] >= 0.75
    assert held["selective_accuracy"] >= 0.9
