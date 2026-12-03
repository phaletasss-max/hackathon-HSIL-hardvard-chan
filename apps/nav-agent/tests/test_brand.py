from pathlib import Path
from fastapi.testclient import TestClient
from index import app
from presentation import render
import base64

c=TestClient(app)
ART=Path(__file__).resolve().parents[1]/"art"

def test_brand_assets():
    for name in ("brand-logo.webp","brand-icon.webp"):
        r=c.get("/assets/"+name)
        assert r.status_code==200 and r.headers["content-type"]=="image/webp"
        assert r.content==(ART/name).read_bytes()
        assert r.content[:4]==b"RIFF" and r.content[8:12]==b"WEBP"
    html=c.get("/").text
    assert 'src="/assets/brand-logo.webp"' in html
    assert 'href="/assets/brand-icon.webp"' in html

def test_brand_embedded_in_bilingual_offline_deck():
    for lang in ("es","en"):
        for offline in (True,False):
            html=render(lang,offline=offline)
            for name in ("brand-logo.webp","brand-icon.webp"):
                assert base64.b64encode((ART/name).read_bytes()).decode() in html
            assert 'alt="RutaSana AI — Andean Health Lab"' in html
