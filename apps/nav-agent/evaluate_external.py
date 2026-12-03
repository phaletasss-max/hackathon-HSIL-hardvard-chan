"""Offline evaluator for team-authored synthetic administrative cases; never real records.

Input JSONL, one object per line: case_id, author_group, expected, text, synthetic.
No output text, only case IDs and aggregate metrics. No networking or model tuning.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

from benchmark import CASES as SMOKE
from intent import MODEL, REFERENCES, keyword_baseline, normalize
from stress_cases import CASES as CHALLENGE
from stress_eval import ratio
from candidate_v2 import predict as candidate_predict

LABELS=set(REFERENCES)|{"abstain"}
FIELDS={"case_id","author_group","expected","text","synthetic"}
ID=re.compile(r"[A-Za-z0-9_-]{1,40}\Z")
KNOWN={normalize(t) for phrases in REFERENCES.values() for t in phrases}
KNOWN.update(normalize(t) for _,t,_ in SMOKE)
KNOWN.update(normalize(t) for phrases in CHALLENGE.values() for t in phrases)

def validate(raw):
    cases=[]
    ids=set()
    seen=set()
    for lineno,line in enumerate(raw.splitlines(),1):
        if not line.strip():
            continue
        try:
            row=json.loads(line)
        except ValueError:
            raise ValueError(f"Invalid JSON at line {lineno}") from None
        if not isinstance(row,dict) or set(row)!=FIELDS or row["synthetic"] is not True:
            raise ValueError(f"Invalid schema/synthetic flag at line {lineno}")
        if not isinstance(row["case_id"],str) or not ID.fullmatch(row["case_id"]) or row["case_id"] in ids:
            raise ValueError(f"Invalid/duplicate case ID at line {lineno}")
        if not isinstance(row["author_group"],str) or not ID.fullmatch(row["author_group"]):
            raise ValueError(f"Invalid group ID at line {lineno}")
        if not isinstance(row["expected"],str) or row["expected"] not in LABELS or not isinstance(row["text"],str) or not 1<=len(row["text"])<=500:
            raise ValueError(f"Invalid label/text length at line {lineno}")
        norm=normalize(row["text"])
        if not norm or norm in KNOWN or norm in seen:
            raise ValueError(f"Empty or overlapping normalized text at line {lineno}")
        # Minimal direct identifier check; not a deidentification guarantee.
        if re.search(r"(?<!\d)\d{8,}(?!\d)|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",row["text"]):
            raise ValueError(f"Possible identifier at line {lineno}")
        ids.add(row["case_id"]);seen.add(norm);cases.append(row)
    if not cases:
        raise ValueError("No cases")
    return cases

def summarize(cases,predict):
    rows=[{"case_id":r["case_id"],"expected":r["expected"],"predicted":predict(r["text"])} for r in cases]
    inside=[r for r in rows if r["expected"]!="abstain"]
    outside=[r for r in rows if r["expected"]=="abstain"]
    accepted=[r for r in rows if r["predicted"]!="abstain"]
    correct=sum(r["expected"]==r["predicted"] for r in inside)
    return {
        "in_scope_accuracy":ratio(correct,len(inside)),
        "in_scope_coverage":ratio(sum(r["predicted"]!="abstain" for r in inside),len(inside)),
        "global_selective_accuracy":ratio(correct,len(accepted)),
        "outside_abstention":ratio(sum(r["predicted"]=="abstain" for r in outside),len(outside)),
        "per_intent":{label:ratio(sum(r["expected"]==r["predicted"]==label for r in rows),sum(r["expected"]==label for r in rows)) for label in sorted(LABELS)},
        "confusion":[{"expected":a,"predicted":b,"n":n} for (a,b),n in sorted(Counter((r["expected"],r["predicted"]) for r in rows).items())],
        "errors":[r for r in rows if r["expected"]!=r["predicted"]],
    }

def run(raw):
    rows=validate(raw)
    counts=Counter(r["expected"] for r in rows)
    return {
        "dataset_sha256":hashlib.sha256(raw.encode("utf-8")).hexdigest(),
        "n":len(rows),"counts":dict(counts),"author_groups":len({r["author_group"] for r in rows}),
        "minimum_sample_target_met":all(counts[k]>=50 for k in REFERENCES) and counts["abstain"]>=100,
        "independence_verified":False,"clinical_validation":False,
        "retrieval":summarize(rows,lambda t:MODEL.predict(t)["intent"]),
        "keywords":summarize(rows,keyword_baseline),
        "experimental_candidate":summarize(rows,candidate_predict),
        "limitations":"Only exact normalized overlap is checked. Synthetic flag and group labels are self-reported. Human review of provenance, near duplicates, language, label quality and patient-data exclusion is required.",
    }

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("dataset",type=Path)
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    try:
        result=run(a.dataset.read_text(encoding="utf-8"))
    except (ValueError,OSError) as exc:
        p.exit(2,f"Evaluation rejected: {exc}\n")
    payload=json.dumps(result,ensure_ascii=False,indent=2)
    if a.out:
        a.out.write_text(payload+"\n",encoding="utf-8")
    else:
        print(payload)
