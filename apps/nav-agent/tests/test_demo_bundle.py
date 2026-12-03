import hashlib
import json
from zipfile import ZipFile
from demo_bundle import export

def test_bundle_manifest_and_reproducibility(tmp_path):
    provenance={"commit":"synthetic-test","dirty":False}
    one=export(tmp_path/"one.zip",provenance)
    two=export(tmp_path/"two.zip",provenance)
    assert one.read_bytes()==two.read_bytes()
    with ZipFile(one) as archive:
        assert archive.testzip() is None
        manifest=json.loads(archive.read("manifest.json"))
        assert not manifest["independent_validation"] and manifest["synthetic_only"]
        assert manifest["provenance"]==provenance
        assert set(archive.namelist())==set(manifest["files"])|{"manifest.json"}
        for name,item in manifest["files"].items():
            body=archive.read(name)
            assert len(body)==item["bytes"]
            assert hashlib.sha256(body).hexdigest()==item["sha256"]
        impact=json.loads(archive.read("impact-example.json"))
        assert impact["result"]["observed"] is False
        assert impact["result"]["delta"]["expected_additional_resolved_tasks"]==150
        assert b'data:image/webp;base64,' in archive.read("rutasana-pitch-en.html")
