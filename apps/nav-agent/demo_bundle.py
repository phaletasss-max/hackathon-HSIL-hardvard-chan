"""Generate a portable, reproducible synthetic evidence bundle. No network."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from benchmark import report as smoke
from stress_eval import report as challenge
from compare_candidate import report as comparison
from impact import ImpactScenario, calculate
from presentation import render
from source_registry import public_catalog

def revision():
    root=Path(__file__).resolve().parent
    try:
        def git(*args):
            return subprocess.check_output(["git",*args],cwd=root,text=True,stderr=subprocess.DEVNULL).strip()
        return {"commit":git("rev-parse","HEAD"),"dirty":bool(git("status","--porcelain"))}
    except (OSError,subprocess.CalledProcessError):
        return {"commit":None,"dirty":None}

def encoded(value):
    return (json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode()

def bundle_files():
    inputs=dict(synthetic=True,monthly_tasks=1000,baseline_success_pct=60,proposed_success_pct=75,
                baseline_minutes=20,proposed_minutes=14,baseline_cost_pen=300,proposed_cost_pen=500)
    return {
        "rutasana-pitch-en.html":render("en",offline=True).encode(),
        "rutasana-pitch-es.html":render("es",offline=True).encode(),
        "brand-logo.webp":(Path(__file__).resolve().parent/"art"/"brand-logo.webp").read_bytes(),
        "brand-icon.webp":(Path(__file__).resolve().parent/"art"/"brand-icon.webp").read_bytes(),
        "benchmark.json":encoded(smoke()),
        "challenge.json":encoded(challenge()),
        "candidate-comparison.json":encoded(comparison()),
        "source-catalog.json":encoded(public_catalog()),
        "impact-example.json":encoded({"inputs":inputs,"result":calculate(ImpactScenario(**inputs))}),
        "READ-ME.txt":("RutaSana AI | HSIL 2027\n"
            "Open either HTML file directly in a browser. This is a static snapshot, not live AI.\n"
            "No real patient data. Developer-authored regression sets are not independent or clinical validation.\n"
            "Impact figures are hypothetical. Source review is pending. Official links require internet if opened.\n"
            "Check manifest.json for revision and SHA-256 of each included file. Hashes are integrity checks, not signatures.\n").encode(),
    }

def export(destination, provenance=None):
    files=bundle_files()
    files["manifest.json"]=encoded({"schema_version":1,"provenance":revision() if provenance is None else provenance,
        "synthetic_only":True,"independent_validation":False,"clinical_validation":False,
        "files":{name:{"bytes":len(body),"sha256":hashlib.sha256(body).hexdigest()} for name,body in sorted(files.items())}})
    destination=Path(destination)
    destination.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(destination,"w") as archive:
        for name,body in sorted(files.items()):
            info=ZipInfo(name,date_time=(1980,1,1,0,0,0))
            info.compress_type=ZIP_DEFLATED
            archive.writestr(info,body)
    return destination

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=Path("evidence/rutasana-demo.zip"))
    args=parser.parse_args()
    print(export(args.out))
