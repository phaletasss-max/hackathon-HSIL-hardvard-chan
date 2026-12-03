"""Hypothetical administrative value calculator, not observed outcomes."""
from pydantic import BaseModel, ConfigDict, Field
from typing import Literal
from decimal import Decimal, ROUND_HALF_UP

class ImpactScenario(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    synthetic: Literal[True]
    monthly_tasks: int = Field(ge=1, le=100000)
    baseline_success_pct: int = Field(ge=0, le=100)
    proposed_success_pct: int = Field(ge=0, le=100)
    baseline_minutes: int = Field(ge=1, le=180)
    proposed_minutes: int = Field(ge=1, le=180)
    baseline_cost_pen: int = Field(ge=0, le=10000000)
    proposed_cost_pen: int = Field(ge=0, le=10000000)

def rounded(value):
    return float(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

def calculate(s: ImpactScenario):
    n=Decimal(s.monthly_tasks)
    base=n*s.baseline_success_pct/100
    proposed=n*s.proposed_success_pct/100
    base_hours=n*s.baseline_minutes/60
    proposed_hours=n*s.proposed_minutes/60
    base_cost=Decimal(s.baseline_cost_pen)
    proposed_cost=Decimal(s.proposed_cost_pen)
    return {
        "mode":"hypothetical_projection",
        "observed":False,
        "clinical_impact_measured":False,
        "currency":"PEN",
        "baseline":{"expected_resolved_tasks":rounded(base),"total_task_hours":rounded(base_hours),
                    "cost_per_resolved_task_pen":rounded(base_cost/base) if base else None},
        "proposed":{"expected_resolved_tasks":rounded(proposed),"total_task_hours":rounded(proposed_hours),
                    "cost_per_resolved_task_pen":rounded(proposed_cost/proposed) if proposed else None},
        "delta":{"expected_additional_resolved_tasks":rounded(proposed-base),
                 "success_percentage_points":s.proposed_success_pct-s.baseline_success_pct,
                 "task_hours_saved":rounded(base_hours-proposed_hours),
                 "time_reduction_pct":rounded(Decimal(100)*(s.baseline_minutes-s.proposed_minutes)/s.baseline_minutes),
                 "incremental_operating_cost_pen":s.proposed_cost_pen-s.baseline_cost_pen},
        "limitations":"Inputs are hypothetical; tasks are not unique patients. Time includes all attempted tasks. No measured clinical outcomes, avoided visits, revenue or cash savings."
    }
