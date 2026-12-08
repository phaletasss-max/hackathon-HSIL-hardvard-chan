import json

from fastapi.testclient import TestClient

from index import app

client = TestClient(app)

HIGH = {"age_band": "6-11", "female": "0", "altitude_band": ">=2000", "natural_region": "Sierra",
        "mother_education": "primary_or_less", "stunting": "yes", "flush_toilet": "0", "electricity": "0",
        "young_siblings": "1+"}
LOW = {"age_band": "18-23", "female": "1", "altitude_band": "<500", "natural_region": "Lima Metropolitana",
       "mother_education": "higher", "stunting": "no", "flush_toilet": "1", "electricity": "1", "young_siblings": "0"}


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_home_page_is_self_contained_and_strict():
    response = client.get("/")
    assert response.status_code == 200
    csp = response.headers["content-security-policy"]
    assert "script-src 'self'" in csp and "unsafe" not in csp and "frame-ancestors 'none'" in csp
    assert response.headers["cache-control"] == "no-store"
    assert response.headers["x-content-type-options"] == "nosniff"
    html = response.text
    assert "HemoAndes" in html and "34,9" in html
    assert "<script>" not in html and ' style="' not in html  # nothing inline, so the CSP holds
    assert "http://" not in html.replace("http://www.w3.org/2000/svg", "")


def test_assets_are_served_with_types():
    assert client.get("/assets/site.css").headers["content-type"].startswith("text/css")
    assert client.get("/assets/site.js").headers["content-type"].startswith("application/javascript")
    assert client.get("/favicon.svg").headers["content-type"].startswith("image/svg+xml")


def test_high_priority_example():
    body = client.post("/api/score", json=HIGH).json()
    assert body["points"] == 16 and body["max_points"] == 19
    assert body["tier"] == "high" and body["diagnosis"] is False
    assert len(body["breakdown"]) == 9
    assert 0 < body["observed_prevalence"] < 1


def test_low_priority_example():
    body = client.post("/api/score", json=LOW).json()
    assert body["points"] == 0 and body["tier"] == "routine"


def test_invalid_answers_are_rejected_without_echo():
    marker = "SYNTHETIC_PRIVATE_MARKER"
    payloads = ({**LOW, "age_band": marker}, {**LOW, "dni": marker}, {k: v for k, v in LOW.items() if k != "stunting"})
    for payload in payloads:
        response = client.post("/api/score", json=payload)
        assert response.status_code == 422
        assert marker not in response.text
        assert response.headers["cache-control"] == "no-store"


def test_body_must_be_small_json():
    assert client.post("/api/score", content="x", headers={"content-type": "text/plain"}).status_code == 415
    big = json.dumps({**LOW, "padding": "x" * 2000})
    assert client.post("/api/score", content=big, headers={"content-type": "application/json"}).status_code == 413


def test_public_endpoints_are_aggregated():
    table = client.get("/api/scorecard").json()
    assert table["max_points"] == 19 and len(table["questions"]) == 9
    evidence = client.get("/api/evidence").json()
    assert evidence["reproduction"], "INEI reproduction rows missing"
    for row in evidence["reproduction"]:
        assert row["published"] == row["ours"]
    assert 0.5 < evidence["auc"] < 1
    assert evidence["n_test"] > 10000
