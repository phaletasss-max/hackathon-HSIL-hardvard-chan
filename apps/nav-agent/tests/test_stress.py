from stress_eval import report, ratio, wilson
from stress_cases import CASES
from intent import REFERENCES, normalize
from benchmark import CASES as SMOKE

def test_frozen_challenge_shape_and_disjoint():
    assert [len(CASES[k]) for k in ("coverage","appointment","referral","facility","abstain")]==[15,15,15,15,30]
    normalized=[normalize(t) for phrases in CASES.values() for t in phrases]
    # Several blank/noise cases intentionally normalize to empty.
    nonempty=[x for x in normalized if x]
    assert len(nonempty)==len(set(nonempty))
    train={normalize(t) for phrases in REFERENCES.values() for t in phrases}
    smoke={normalize(t) for _,t,_ in SMOKE}
    assert not set(nonempty)&(train|smoke)

def test_report_is_reproducible_and_has_global_denominator():
    a=report()
    assert a==report() and a["n"]==90
    assert not a["independent_validation"] and not a["clinical_validation"]
    assert len(a["dataset_sha256"])==64
    for method in ("retrieval","keywords"):
        m=a[method]
        assert sum(x["n"] for x in m["confusion"])==90
        assert m["outside_false_acceptance"]["k"]+m["outside_abstention"]["k"]==30
        assert m["global_selective_accuracy"]["n"]==m["in_scope_coverage"]["k"]+m["outside_false_acceptance"]["k"]

def test_intervals_and_empty_denominator():
    assert ratio(0,0)["value"] is None and wilson(0,0) is None
    lo,hi=wilson(10,10)
    assert 0<lo<hi<=1
