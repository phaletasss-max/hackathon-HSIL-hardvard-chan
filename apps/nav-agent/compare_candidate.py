"""Exposed regression sets only: compare candidate without replacing deployed demo."""
import json
from candidate_v2 import predict
from intent import MODEL
from stress_eval import evaluate
from benchmark import evaluate as smoke_evaluate

def report():
    return {
        "candidate":"scope-gate-v2-experimental",
        "production_changed":False,
        "independent_validation":False,
        "clinical_validation":False,
        "challenge_already_seen":True,
        "smoke":{"baseline":smoke_evaluate(lambda t:MODEL.predict(t)["intent"]),"candidate":smoke_evaluate(predict)},
        "challenge":{"baseline":evaluate(lambda t:MODEL.predict(t)["intent"]),"candidate":evaluate(predict)},
        "limitations":"Hand-written scope rules after reviewing known failures. May miss many unsafe or ambiguous requests. Not a clinical alarm detector. Requires independent evaluation before adoption.",
    }

if __name__=="__main__":
    print(json.dumps(report(),ensure_ascii=False,sort_keys=True))
