"""Sequential warm loopback measurements, no remote requests or real patient data."""
import json
import math
import platform
from statistics import median
from time import perf_counter
from urllib.request import Request, urlopen
from urllib.parse import urlsplit

def percentile(values, q):
    if not values or not 0 < q <= 1:
        raise ValueError("invalid percentile")
    return sorted(values)[math.ceil(len(values)*q)-1]

def request(base, route, payload=None):
    data=None if payload is None else json.dumps(payload).encode()
    req=Request(base+route,data=data,headers={"Content-Type":"application/json"} if data else {})
    start=perf_counter()
    with urlopen(req,timeout=10) as response:
        body=response.read()
        if response.status!=200:
            raise RuntimeError("unexpected response")
    return (perf_counter()-start)*1000,len(body)

def measure(base="http://127.0.0.1:8765", repeats=40):
    parsed=urlsplit(base)
    if parsed.scheme!="http" or parsed.hostname!="127.0.0.1" or parsed.path or parsed.query or parsed.fragment or parsed.username:
        raise ValueError("local loopback server only")
    if not 10<=repeats<=200:
        raise ValueError("repeats must be 10–200")
    cases=[
        ("health","/health",None),
        ("navigation","/api/demo",{"synthetic":True,"scenario":"coverage","insurance":"SIS"}),
        ("metrics","/api/metrics",None),
        ("challenge","/api/metrics/challenge",None),
        ("sources","/api/sources",None),
    ]
    results={}
    for name,path,payload in cases:
        for _ in range(5):
            request(base,path,payload)
        samples=[request(base,path,payload) for _ in range(repeats)]
        times=[t for t,_ in samples]
        results[name]={"n":repeats,"median_ms":round(median(times),3),"p95_ms":round(percentile(times,.95),3),
                       "max_ms":round(max(times),3),"body_bytes":samples[0][1],"errors":0}
    assets={path:request(base,path)[1] for path in ("/","/assets/site.css","/assets/site.js","/assets/hero.webp","/assets/concept.webp","/assets/brand-logo.webp","/assets/brand-icon.webp")}
    return {"method":"warm-sequential-loopback-http","python":platform.python_version(),"platform":platform.system(),
            "warmups_per_endpoint":5,"concurrency":1,"endpoints":results,
            "initial_asset_bytes":assets,"total_asset_bytes":sum(assets.values()),
            "limitations":"Uncompressed response bodies; excludes HTTP headers, TLS, network, cold starts, render and user task time. Not a Vercel or clinical SLA."}

if __name__=="__main__":
    print(json.dumps(measure(),indent=2))
