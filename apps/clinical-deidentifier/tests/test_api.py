from fastapi.testclient import TestClient
from index import app
from deidentifier import redact
c = TestClient(app)

def test_patterns():
    result = redact("Nombre: Persona Ficticia\nDNI: 00000000\nDirección: Calle Inventada 123\nFecha 01/01/2000\nCorreo: demo@example.org")
    for raw in ["Persona Ficticia", "00000000", "Calle Inventada", "01/01/2000", "demo@example.org"]:
        assert raw not in result["redacted_text"]
    assert result["report"]["requires_human_review"] is True
    assert result["report"]["compliance_certified"] is False

def test_api():
    assert c.post("/redact", json={"synthetic": True, "text": "DNI: 00000000"}).status_code == 200

def test_reject_real():
    assert c.post("/redact", json={"synthetic": False, "text": "demo"}).status_code == 422


def test_validation_does_not_echo_input():
    response = c.post("/redact", json={"synthetic": False, "unexpected": "SYNTHETIC_PRIVATE_MARKER"})
    assert response.status_code == 422
    assert "SYNTHETIC_PRIVATE_MARKER" not in response.text
    assert response.headers["cache-control"] == "no-store"
    assert c.get("/health").headers["cache-control"] == "no-store"
