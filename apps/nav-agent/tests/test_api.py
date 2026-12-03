from fastapi.testclient import TestClient
from index import app
c = TestClient(app)
case = dict(synthetic=True, district="Arequipa", insurance="SIS", language="es", urgent_example=False)

def test_health():
    assert c.get("/health").json()["mode"] == "synthetic"

def test_navigation():
    assert c.post("/navigate", json=case).json()["source"] == "https://www.gob.pe/sis"

def test_urgent_precedes_language():
    assert c.post("/navigate", json={**case, "urgent_example": True, "language": "qu"}).json()["status"] == "urgent_example"

def test_quechua_abstains():
    assert c.post("/navigate", json={**case, "language": "qu"}).json()["status"] == "abstain"

def test_reject_non_synthetic():
    assert c.post("/navigate", json={**case, "synthetic": False}).status_code == 422


def test_validation_does_not_echo_input():
    response = c.post("/navigate", json={"synthetic": False, "unexpected": "SYNTHETIC_PRIVATE_MARKER"})
    assert response.status_code == 422
    assert "SYNTHETIC_PRIVATE_MARKER" not in response.text
    assert response.headers["cache-control"] == "no-store"
    assert c.get("/health").headers["cache-control"] == "no-store"
