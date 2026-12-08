"""Download ENDES microdata zips into data/raw/<year>/<module>/ and record their SHA-256.

Usage (from apps/anemia-predictor): python -m pipeline.download [year ...]
Only the CSV files are extracted. The manifest (URLs, sizes, hashes; no data) is written to
pipeline/manifest.json after every module, so others can verify they analysed the same files.
A failed module is reported and skipped; the exit status is 1 if any module failed.
"""
import hashlib
import json
from pathlib import Path
import sys
import time
import urllib.error
import urllib.request
import zipfile

from pipeline.sources import SURVEYS, modules

APP = Path(__file__).resolve().parents[1]
RAW = APP / "data" / "raw"
MANIFEST = APP / "pipeline" / "manifest.json"
MAX_MEMBER_BYTES = 1 << 30  # refuse absurd archive members (zip bombs)


def fetch(url, target):
    """Download url to target atomically; a 404 is not retried."""
    partial = target.with_suffix(".part")
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research download)"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=300) as response, open(partial, "wb") as out:
                while chunk := response.read(1 << 20):
                    out.write(chunk)
            partial.replace(target)
            return
        except urllib.error.HTTPError as error:
            if error.code == 404 or attempt == 2:
                raise
        except OSError:
            if attempt == 2:
                raise
        time.sleep(5 * (attempt + 1))


def extract_csv(archive, folder):
    names = []
    with zipfile.ZipFile(archive) as bundle:
        for member in bundle.infolist():
            name = Path(member.filename).name
            if member.is_dir() or not name.lower().endswith(".csv"):
                continue
            if member.file_size > MAX_MEMBER_BYTES:
                raise ValueError(f"{name}: member larger than {MAX_MEMBER_BYTES} bytes")
            # Flatten paths: never trust directory components inside the archive.
            (folder / name).write_bytes(bundle.read(member))
            names.append(name)
    return sorted(names)


def save(manifest):
    MANIFEST.write_text(json.dumps(dict(sorted(manifest.items())), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def main(years):
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
    failures = []
    for year in years:
        for role, survey, module, url in modules(year):
            folder = RAW / str(year) / str(module)
            folder.mkdir(parents=True, exist_ok=True)
            archive = folder / f"{survey}-Modulo{module}.zip"
            try:
                if not archive.exists():
                    print(f"downloading {year} {role} {url}", flush=True)
                    fetch(url, archive)
                if not zipfile.is_zipfile(archive):
                    archive.unlink()
                    raise ValueError("not a zip archive")
                data = archive.read_bytes()
                files = extract_csv(archive, folder)
            except (OSError, ValueError, zipfile.BadZipFile) as error:
                failures.append(f"{year} {role}: {error}")
                print(f"FAILED {year} {role} {url}: {error}", flush=True)
                continue
            manifest[f"{year}-{role}"] = {"year": year, "role": role, "survey": survey, "module": module, "url": url,
                                          "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "csv": files}
            save(manifest)
            print(f"{year} {role}: {len(data):,} bytes, {files}", flush=True)
    if failures:
        print("failed modules:\n  " + "\n  ".join(failures), flush=True)
        raise SystemExit(1)


if __name__ == "__main__":
    main([int(y) for y in sys.argv[1:]] or sorted(SURVEYS))
