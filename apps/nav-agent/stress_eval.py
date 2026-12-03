"""Reproducible diagnostics; never an acceptance claim for real patients."""
import hashlib
import json
from collections import Counter
from math import sqrt
from intent import MODEL, keyword_baseline, normalize
from stress_cases import CASES

def wilson(k, n):
    if not n:
        return None
    z=1.959963984540054
    p=k/n
    den=1+z*z/n
    center=(p+z*z/(2*n))/den
    half=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return [max(0.0,center-half),min(1.0,center+half)]

def ratio(k,n):
    return {"k":k,"n":n,"value":k/n if n else None,"wilson95":wilson(k,n)}

def evaluate(predict):
    rows=[{"expected":label,"predicted":predict(text),"case_id":f"{label}-{i+1:02}"} for label,phrases in CASES.items() for i,text in enumerate(phrases)]
    inside=[r for r in rows if r["expected"]!="abstain"]
    outside=[r for r in rows if r["expected"]=="abstain"]
    answered=[r for r in rows if r["predicted"]!="abstain"]
    correct=sum(r["expected"]==r["predicted"] for r in inside)
    wrong_out=sum(r["predicted"]!="abstain" for r in outside)
    return {
        "in_scope_accuracy":ratio(correct,len(inside)),
        "in_scope_coverage":ratio(sum(r["predicted"]!="abstain" for r in inside),len(inside)),
        "global_selective_accuracy":ratio(correct,len(answered)),
        "outside_abstention":ratio(len(outside)-wrong_out,len(outside)),
        "outside_false_acceptance":ratio(wrong_out,len(outside)),
        "per_intent":{label:ratio(sum(r["expected"]==r["predicted"]==label for r in rows),len(phrases)) for label,phrases in CASES.items()},
        "confusion":[{"expected":a,"predicted":b,"n":n} for (a,b),n in sorted(Counter((r["expected"],r["predicted"]) for r in rows).items())],
        "errors":[r for r in rows if r["expected"]!=r["predicted"]],
    }

def report():
    payload=json.dumps(CASES,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
    return {
        "version":"developer-challenge-v1","independent_validation":False,"clinical_validation":False,
        "n":sum(map(len,CASES.values())),"dataset_sha256":hashlib.sha256(payload).hexdigest(),
        "retrieval":evaluate(lambda text: MODEL.predict(text)["intent"]),
        "keywords":evaluate(keyword_baseline),
        "limitations":"Developer-written challenge set; not representative. Wilson intervals are descriptive only and do not establish external validity. Outside-scope labels are not a clinical triage benchmark. Frozen model; no tuning on this set.",
    }

if __name__=="__main__":
    print(json.dumps(report(),ensure_ascii=False,sort_keys=True))
