from fastapi.testclient import TestClient
from index import app
from stress_eval import report

def test_challenge_endpoint():
    c=TestClient(app)
    r=c.get("/api/metrics/challenge")
    assert r.status_code==200 and r.json()==report()
    assert r.headers["cache-control"]=="no-store"
    assert "challenge-compare" in c.get("/").text
