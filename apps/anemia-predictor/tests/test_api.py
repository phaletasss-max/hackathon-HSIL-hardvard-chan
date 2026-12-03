from fastapi.testclient import TestClient
from index import app
c = TestClient(app)

def test_health():
    assert c.get("/health").status_code == 200

def test_score_reproducible():
    data = {"synthetic": True, "scenario": "A"}
    a = c.post("/demo-score", json=data).json()
    b = c.post("/demo-score", json=data).json()
    assert a == b
    assert 0 <= a["synthetic_score"] <= 1
    assert a["metrics"]["test_size"] == 150
    assert a["clinical_validity"] is False

def test_reject_real_or_unknown():
    assert c.post("/demo-score", json={"synthetic": False, "scenario": "A"}).status_code == 422
    assert c.post("/demo-score", json={"synthetic": True, "scenario": "C"}).status_code == 422


def test_validation_does_not_echo_input():
    response = c.post("/demo-score", json={"synthetic": False, "unexpected": "SYNTHETIC_PRIVATE_MARKER"})
    assert response.status_code == 422
    assert "SYNTHETIC_PRIVATE_MARKER" not in response.text
    assert response.headers["cache-control"] == "no-store"
    assert c.get("/health").headers["cache-control"] == "no-store"
