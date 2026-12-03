import pytest
from fastapi.testclient import TestClient
from index import app
from impact import ImpactScenario, calculate

c=TestClient(app)
BASE=dict(synthetic=True,monthly_tasks=1000,baseline_success_pct=60,proposed_success_pct=75,
          baseline_minutes=20,proposed_minutes=14,baseline_cost_pen=300,proposed_cost_pen=500)

def test_hypothetical_example():
    r=c.post("/api/impact",json=BASE)
    assert r.status_code==200
    result=r.json()
    assert result["observed"] is False and result["clinical_impact_measured"] is False
    assert result["baseline"]["expected_resolved_tasks"]==600
    assert result["proposed"]["expected_resolved_tasks"]==750
    assert result["delta"]=={"expected_additional_resolved_tasks":150,"success_percentage_points":15,
                             "task_hours_saved":100,"time_reduction_pct":30,"incremental_operating_cost_pen":200}
    assert result["baseline"]["cost_per_resolved_task_pen"]==.5
    assert result["proposed"]["cost_per_resolved_task_pen"]==.67

def test_negative_and_zero_resolution():
    data=BASE|{"proposed_success_pct":0,"proposed_minutes":30,"proposed_cost_pen":100}
    r=calculate(ImpactScenario(**data))
    assert r["proposed"]["cost_per_resolved_task_pen"] is None
    assert r["delta"]["expected_additional_resolved_tasks"]==-600
    assert r["delta"]["time_reduction_pct"]==-50
    assert r["delta"]["incremental_operating_cost_pen"]==-200

@pytest.mark.parametrize("extra",[
    {"monthly_tasks":0},{"monthly_tasks":100001},{"baseline_success_pct":101},
    {"proposed_success_pct":-1},{"baseline_minutes":0},{"proposed_minutes":181},
    {"proposed_cost_pen":-1},{"synthetic":False},{"monthly_tasks":"1000"},
    {"monthly_tasks":True},{"private_note":"PRIVATE_MARKER"}
])
def test_invalid_inputs(extra):
    r=c.post("/api/impact",json=BASE|extra)
    assert r.status_code==422 and "PRIVATE_MARKER" not in r.text

def test_guard_applies():
    r=c.post("/api/impact",content="x"*2049,headers={"content-type":"application/json"})
    assert r.status_code==413 and r.headers["cache-control"]=="no-store"
