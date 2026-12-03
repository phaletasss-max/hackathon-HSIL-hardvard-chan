from fastapi.testclient import TestClient
from index import app
from intent import MODEL, SOURCES, resolve
from benchmark import report, CASES
import pytest

client = TestClient(app)

@pytest.mark.parametrize("insurer", list(SOURCES))
@pytest.mark.parametrize("language", ["es","qu"])
def test_urgent_before_model(insurer, language):
    result = resolve("demo", insurer, language, True)
    assert result["intent"] == "urgent_example" and not result["model_used"] and result["source"] is None

@pytest.mark.parametrize("insurer", list(SOURCES))
def test_correct_source(insurer):
    result = client.post("/api/demo",json={"synthetic":True,"scenario":"coverage","insurance":insurer})
    assert result.status_code == 200 and result.json()["source"] == SOURCES[insurer]

@pytest.mark.parametrize("scenario,expected", [("quechua","abstain"),("urgent","urgent_example")])
def test_demo_gates(scenario,expected):
    result = client.post("/api/demo",json={"synthetic":True,"scenario":scenario,"insurance":"SIS"}).json()
    assert result["intent"] == expected and not result["model_used"]

def test_no_free_text():
    result = client.post("/api/demo",json={"synthetic":True,"scenario":"coverage","insurance":"SIS","text":"PRIVATE_MARKER"})
    assert result.status_code == 422 and "PRIVATE_MARKER" not in result.text

def test_metrics_are_computed_and_consistent():
    data = client.get("/api/metrics").json()
    assert data == report() and data["independent_validation"] is False
    assert len(CASES)==30
    for name in ["retrieval","keywords"]:
        m = data[name]
        assert sum(row["n"] for row in m["confusion"])==30
        assert m["intent_accuracy"] == m["correct_in_scope"]/20
        assert m["outside_abstention"] == m["rejected_outside"]/10
    assert data["explicit_urgent_gate"]["passed"]==6

def test_empty_and_unknown():
    assert MODEL.predict("")["intent"] == "abstain"
    assert MODEL.predict("xyz qqq 123")["intent"] == "abstain"

def test_no_claim_of_clinical_assessment():
    for scenario in ["coverage","appointment","referral","facility","outside","quechua","urgent"]:
        result=client.post("/api/demo",json={"synthetic":True,"scenario":scenario,"insurance":"SIS"}).json()
        assert result["clinical_assessment"] is False
