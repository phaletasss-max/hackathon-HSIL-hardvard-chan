import pytest
from urllib.parse import urlsplit
from fastapi.testclient import TestClient
from index import app
from source_registry import evidence, CATALOG, ROUTES

c=TestClient(app)

@pytest.mark.parametrize("insurance",list(ROUTES))
@pytest.mark.parametrize("intent",["coverage","appointment","referral","facility"])
def test_curated_route(insurance,intent):
    refs=evidence(insurance,intent)
    assert len(refs)==1
    ref=refs[0]
    assert urlsplit(ref["url"]).scheme=="https"
    assert urlsplit(ref["url"]).hostname in {"www.gob.pe","www.essalud.gob.pe"}
    assert not ref["district_verified"] and not ref["availability_verified"]
    assert ref["review_status"]=="team_review_pending"

@pytest.mark.parametrize("scenario",["urgent","quechua","outside"])
def test_no_evidence_for_nonadministrative(scenario):
    r=c.post("/api/demo",json={"synthetic":True,"insurance":"SIS","scenario":scenario})
    assert r.status_code==200 and r.json()["evidence"]==[]

def test_specific_portal_and_catalog():
    result=c.post("/api/demo",json={"synthetic":True,"insurance":"SIS","scenario":"coverage"}).json()
    assert result["source"]=="https://www.gob.pe/sis"  # backward compatibility
    assert result["evidence"][0]["id"]=="sis-status"
    catalog=c.get("/api/sources").json()
    assert len(catalog["sources"])==len(CATALOG)==6
    assert not catalog["live"] and not catalog["team_review_complete"]
