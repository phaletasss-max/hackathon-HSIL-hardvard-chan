from fastapi.testclient import TestClient
from index import app

client = TestClient(app)

def test_home():
    r=client.get("/")
    assert r.status_code==200 and "text/html" in r.headers["content-type"]
    assert 'lang="es"' in r.text and 'id="scenario-form"' in r.text
    assert 'id="metrics"' in r.text and 'Solo escenarios ficticios' in r.text
    assert "script-src 'self'" in r.headers["content-security-policy"]
    assert "unsafe-inline" not in r.headers["content-security-policy"]

def test_assets():
    assert "text/css" in client.get("/assets/site.css").headers["content-type"]
    assert "application/javascript" in client.get("/assets/site.js").headers["content-type"]
    assert "prefers-reduced-motion" in client.get("/assets/site.css").text
    js=client.get("/assets/site.js").text
    assert "/api/demo" in js and "/api/metrics" in js
    assert "innerHTML" not in js

def test_security_headers():
    r=client.get("/")
    assert r.headers["cache-control"]=="no-store"
    assert r.headers["x-content-type-options"]=="nosniff"
    assert r.headers["referrer-policy"]=="no-referrer"

def test_local_artwork():
    for path in ("/assets/hero.webp", "/assets/concept.webp"):
        r=client.get(path)
        assert r.status_code==200 and r.headers["content-type"]=="image/webp"
        assert r.content[:4]==b"RIFF" and r.content[8:12]==b"WEBP"
    home=client.get("/")
    assert "img-src 'self'" in home.headers["content-security-policy"]
    assert '/assets/hero.webp' in home.text and '/assets/concept.webp' in home.text
    assert 'class="journey"' in home.text

def test_guided_route_and_reset():
    home=client.get("/").text
    for marker in ("step-insurance", "step-need", "step-result", "route-steps", "reset-demo", "result-technical"):
        assert f'id="{marker}"' in home
    js=client.get("/assets/site.js").text
    assert "AbortController" in js and "requestVersion" in js
    assert "routeCopy" in js and "removeAttribute('href')" in js
