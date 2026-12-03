import json
import pytest
from evaluate_external import run, validate

def row(**kwargs):
    return {"case_id":"demo-01","author_group":"team-a","expected":"coverage","text":"podría averiguar si mi plan está vigente", "synthetic":True, **kwargs}

def data(*rows):
    return "\n".join(json.dumps(r,ensure_ascii=False) for r in rows)

def test_report_excludes_input_text_and_handles_empty_classes():
    r=row()
    result=run(data(r))
    assert result["n"]==1 and not result["independence_verified"]
    assert result["experimental_candidate"]["in_scope_accuracy"]["n"]==1
    assert not result["minimum_sample_target_met"]
    assert result["retrieval"]["outside_abstention"]["n"]==0
    assert r["text"] not in json.dumps(result,ensure_ascii=False)

@pytest.mark.parametrize("bad",[
    row(synthetic=False),row(text="consultar seguro activo"),row(text="quiero comprobar mi afiliación"),
    row(text="¿Mi afiliación todavía está activa?"),row(text="demo@example.org"),
    row(text="00000000"),row(expected="diagnosis"),row(extra="no"),row(case_id="contains spaces"),
])
def test_bad_rows_rejected(bad):
    with pytest.raises(ValueError):
        validate(data(bad))

def test_duplicates_rejected():
    with pytest.raises(ValueError):
        validate(data(row(),row(case_id="demo-02")))
