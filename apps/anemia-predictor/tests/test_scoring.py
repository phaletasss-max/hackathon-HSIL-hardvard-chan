from index import Answers
from scoring import MAX_POINTS, QUESTIONS, THRESHOLDS, public_table, tier_for


def test_api_model_accepts_exactly_the_published_answers():
    properties = Answers.model_json_schema()["properties"]
    for key, _, options in QUESTIONS:
        assert set(properties[key]["enum"]) == {value for value, _ in options}
    assert set(properties) == {key for key, _, _ in QUESTIONS}


def test_tiers_cover_the_scale():
    assert tier_for(0) == "routine"
    assert tier_for(THRESHOLDS["medium"] - 1) == "routine"
    assert tier_for(THRESHOLDS["medium"]) == "medium"
    assert tier_for(THRESHOLDS["high"] - 1) == "medium"
    assert tier_for(THRESHOLDS["high"]) == "high"
    assert tier_for(MAX_POINTS) == "high"


def test_higher_priority_tiers_had_more_anaemia_in_held_out_years():
    tiers = public_table()["tiers"]
    assert tiers["high"]["prevalence"] > tiers["medium"]["prevalence"] > tiers["routine"]["prevalence"]
    shares = sum(tiers[key]["share_of_children"] for key in tiers)
    assert abs(shares - 1) < 1e-3


def test_points_are_small_non_negative_integers():
    for question in public_table()["questions"]:
        points = [answer["points"] for answer in question["answers"]]
        assert min(points) == 0 and all(isinstance(p, int) and 0 <= p <= 6 for p in points)
