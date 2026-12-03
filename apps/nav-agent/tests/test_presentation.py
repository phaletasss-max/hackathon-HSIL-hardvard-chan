import hashlib
import base64
import re
import pytest
from fastapi.testclient import TestClient
from index import app
from presentation import render, CSS
from compare_candidate import report

c=TestClient(app)

@pytest.mark.parametrize("lang",["en","es"])
def test_live_deck(lang):
    r=c.get("/present",params={"lang":lang})
    assert r.status_code==200 and f'<html lang="{lang}">' in r.text
    assert 'href="/#demo"' in r.text
    digest=base64.b64encode(hashlib.sha256(CSS.encode()).digest()).decode()
    assert f"'sha256-{digest}'" in r.headers["content-security-policy"]
    m=report()["challenge"]["candidate"]["in_scope_accuracy"]
    assert f'{m["k"]}/{m["n"]} ({100*m["value"]:.1f}%)' in r.text

@pytest.mark.parametrize("lang",["en","es"])
def test_offline_has_no_live_resource_dependencies(lang):
    html=render(lang,offline=True)
    assert 'href="/#demo"' not in html and 'href="/present' not in html
    assert 'src="data:image/webp;base64,' in html
    assert "<script" not in html
    assert not re.search(r'(?:src|href)="(?:/assets|/api)',html)
    assert "30/30 (100.0%)" in html  # abstention, not false acceptance

def test_language_validation():
    r=c.get("/present",params={"lang":"PRIVATE_MARKER"})
    assert r.status_code==422 and "PRIVATE_MARKER" not in r.text

@pytest.mark.parametrize("lang",["en","es"])
def test_editorial_layout(lang):
    html=render(lang)
    for marker in ('class="hero-art"','class="signal-strip"','class="route-line"','class="evidence-panel"','class="next-panel"'):
        assert marker in html
    assert html.count('class="chart-row"')==3
    assert html.count('class="chart-line"')==6
    assert 'aria-current="page"' in html

@pytest.mark.parametrize("lang",["en","es"])
def test_walkthrough_and_language_controls(lang):
    html=render(lang)
    assert html.count('class="case"')==4
    assert 'id="case-urgent"' in html and 'id="case-quechua"' in html
    assert 'href="/present?lang=es" lang="es" hreflang="es"' in html
    assert 'href="/present?lang=en" lang="en" hreflang="en"' in html
    assert 'aria-label="Español"' in html and 'aria-label="English"' in html
    assert 'class="case-stack"' in render(lang,offline=True)
    if lang=="en":
        assert "Explicitly simulated alarm" in html
        assert "draft translation" in html


def test_motion_is_local_and_optional():
    from motion import JS
    r=c.get("/present")
    digest=base64.b64encode(hashlib.sha256(JS.encode()).digest()).decode()
    assert f"script-src 'sha256-{digest}'" in r.headers["content-security-policy"]
    assert "<script>"+JS+"</script>" in r.text
    assert "prefers-reduced-motion" in CSS and "animation-timeline:view()" in CSS
    assert "<script" not in render("es",offline=True)
    assert 'class="motion-progress"' in c.get("/").text

@pytest.mark.parametrize("lang",["en","es"])
def test_architecture_separates_current_and_future(lang):
    for offline in (True,False):
        html=render(lang,offline=offline)
        assert 'id="architecture"' in html and 'href="#architecture"' in html
        assert html.count('class="arch-node"')==5
        assert "ScopeGate v2" in html and "RAG + LLM" in html and "ClinShield" in html
        assert ("not active in demo" if lang=="en" else "no activa en la demo") in html

@pytest.mark.parametrize("lang",["en","es"])
def test_presenter_mode_and_team(lang):
    from presenter_ui import JS
    response=c.get("/present",params={"lang":lang})
    html=response.text
    assert 'id="team"' in html and html.count('class="team-card"')==5
    assert 'id="presenter-launch"' in html and 'id="presenter-controls"' in html
    digest=base64.b64encode(hashlib.sha256(JS.encode()).digest()).decode()
    assert f"'sha256-{digest}'" in response.headers["content-security-policy"]
    assert "<script>"+JS+"</script>" in html
    offline=render(lang,offline=True)
    assert 'id="team"' in offline and 'id="presenter-launch"' not in offline and "<script" not in offline
