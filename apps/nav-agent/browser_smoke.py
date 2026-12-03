"""Real Chromium smoke tests; never enters patient information."""
from pathlib import Path
import json
import subprocess
import sys
import time
from urllib.request import urlopen
from playwright.sync_api import sync_playwright, expect
from benchmark import report
from stress_eval import report as stress_report
from compare_candidate import report as candidate_report
from performance import measure
from presentation import render as render_presentation

OUT = Path("evidence")
URL = "http://127.0.0.1:8765"

def main():
    OUT.mkdir(exist_ok=True)
    server = subprocess.Popen([sys.executable, "-m", "uvicorn", "index:app", "--host", "127.0.0.1", "--port", "8765", "--no-access-log"])
    try:
        for _ in range(80):
            try:
                with urlopen(URL+"/health",timeout=1) as r:
                    if r.status==200: break
            except OSError: time.sleep(.25)
        else: raise RuntimeError("Server not ready")
        with sync_playwright() as p:
            browser=p.chromium.launch()
            errors=[]
            desktop=browser.new_page(viewport={"width":1440,"height":1000},reduced_motion="reduce")
            desktop.on("pageerror",lambda error: errors.append(str(error)))
            desktop.goto(URL)
            desktop.keyboard.press("Tab")
            expect(desktop.locator(".skip")).to_be_focused()
            desktop.keyboard.press("Enter")
            expect(desktop.locator("#main")).to_be_focused()
            expect(desktop.locator("#metrics .metric")).to_have_count(3)
            for selector in [".brand-logo", ".art-hero img", ".concept-art img"]:
                img=desktop.locator(selector)
                img.scroll_into_view_if_needed()
                expect(img).to_be_visible()
                assert img.evaluate("(el)=>el.complete && el.naturalWidth > 0")
            desktop.locator("#main").scroll_into_view_if_needed()
            expect(desktop.locator("#compare tr")).to_have_count(4)
            expect(desktop.locator("#challenge-compare tr")).to_have_count(5)
            expect(desktop.locator("#challenge-status")).to_contain_text("90 casos")
            desktop.locator("#run").click()
            expect(desktop.locator("#result-title")).to_have_text("Verificación de afiliación")
            expect(desktop.locator("#result-source")).to_have_attribute("href","https://www.gob.pe/sis")
            expect(desktop.locator("#route-steps li")).to_have_count(3)
            expect(desktop.locator("#result-title")).to_be_focused()
            expect(desktop.locator("#source-evidence")).to_be_visible()
            expect(desktop.locator("#source-direct")).to_have_attribute("href","https://www.gob.pe/97742-plataforma-conect-sis-servicio-de-consulta-en-linea")
            expect(desktop.locator("#step-result")).to_have_attribute("aria-current","step")
            desktop.locator("#result-technical summary").click()
            expect(desktop.locator("#result-score")).to_be_visible()
            desktop.locator("#insurance").select_option("EsSalud")
            expect(desktop.locator("#result-source")).to_be_hidden()
            expect(desktop.locator("#route-steps")).to_be_hidden()
            desktop.locator("#scenario").select_option("referral")
            desktop.locator("#run").click()
            expect(desktop.locator("#result-title")).to_have_text("Referencia sanitaria")
            expect(desktop.locator("#result-source")).to_have_attribute("href","https://www.essalud.gob.pe/")
            desktop.locator("#scenario").select_option("urgent")
            desktop.locator("#run").click()
            expect(desktop.locator("#result-title")).to_have_text("Alarma simulada")
            expect(desktop.locator("#result")).to_have_attribute("data-state","urgent")
            expect(desktop.locator("#source-evidence")).to_be_hidden()
            expect(desktop.locator("#route-steps")).to_be_hidden()
            expect(desktop.locator("#result-source")).to_be_hidden()
            desktop.locator("#scenario").select_option("quechua")
            desktop.locator("#run").click()
            expect(desktop.locator("#result-title")).to_have_text("Necesita revisión humana")
            desktop.locator("#scenario").select_option("coverage")
            desktop.locator("#insurance").select_option("SIS")
            desktop.locator("#run").click()
            expect(desktop.locator("#result-title")).to_have_text("Verificación de afiliación")
            desktop.locator("#impact-run").click()
            expect(desktop.locator("#impact-output")).to_be_visible()
            expect(desktop.locator("#impact-extra")).to_have_text("+150")
            expect(desktop.locator("#impact-hours")).to_have_text("+100 h")
            expect(desktop.locator("#impact-compare tr")).to_have_count(3)
            desktop.locator("#proposed-success").fill("0")
            expect(desktop.locator("#impact-output")).to_be_hidden()
            desktop.locator("#impact-run").click()
            expect(desktop.locator("#impact-extra")).to_have_text("-600")
            expect(desktop.locator("#impact-compare")).to_contain_text("No definido")
            desktop.locator("#impact-reset").click()
            expect(desktop.locator("#proposed-success")).to_have_value("75")
            desktop.locator("#impact-run").click()
            expect(desktop.locator("#impact-extra")).to_have_text("+150")
            desktop.screenshot(path=str(OUT/"desktop.png"),full_page=True)
            desktop.locator("#reset-demo").click()
            expect(desktop.locator("#insurance")).to_be_focused()
            expect(desktop.locator("#result-source")).to_be_hidden()
            expect(desktop.locator("#step-insurance")).to_have_attribute("aria-current","step")
            expect(desktop.locator("#source-evidence")).to_be_hidden()
            desktop.route("**/api/demo", lambda route: route.abort())
            desktop.locator("#run").click()
            expect(desktop.locator("#result-status")).to_have_text("NO DISPONIBLE")
            expect(desktop.locator("#result-source")).to_be_hidden()
            expect(desktop.locator("#run")).to_be_enabled()
            desktop.unroute("**/api/demo")
            mobile=browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True,reduced_motion="reduce")
            mobile.on("pageerror",lambda error: errors.append(str(error)))
            mobile.goto(URL)
            expect(mobile.locator("#metrics .metric")).to_have_count(3)
            assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Horizontal overflow"
            assert mobile.locator(".art-hero img").evaluate("(el)=>el.complete && el.naturalWidth > 0")
            assert mobile.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches")
            mobile.locator("#run").click()
            expect(mobile.locator("#result-title")).to_have_text("Verificación de afiliación")
            mobile.screenshot(path=str(OUT/"mobile.png"),full_page=True)
            narrow=browser.new_page(viewport={"width":320,"height":720},reduced_motion="reduce")
            narrow.on("pageerror",lambda error: errors.append(str(error)))
            narrow.goto(URL)
            expect(narrow.locator("#challenge-compare tr")).to_have_count(5)
            overflow=narrow.evaluate("""() => ({width:innerWidth,scroll:document.documentElement.scrollWidth, offenders:[...document.querySelectorAll("body *")].filter(e=>e.getBoundingClientRect().right>innerWidth+1 && !e.closest(".table-wrap")).slice(0,15).map(e=>({tag:e.tagName,id:e.id,cls:String(e.className),right:e.getBoundingClientRect().right}))})""")
            assert overflow["scroll"]<=overflow["width"], overflow
            narrow.locator("#run").click()
            expect(narrow.locator("#source-evidence")).to_be_visible()
            assert narrow.evaluate("document.documentElement.scrollWidth <= innerWidth"), "320px result overflow"
            narrow.locator("#impact-run").click()
            expect(narrow.locator("#impact-output")).to_be_visible()
            assert narrow.evaluate("document.documentElement.scrollWidth <= innerWidth"), "320px impact overflow"
            narrow.screenshot(path=str(OUT/"narrow-320.png"),full_page=True)
            narrow.close()
            # No external resources required by the presentation.
            for lang in ("en","es"):
                deck=browser.new_page(viewport={"width":1440,"height":900},reduced_motion="reduce")
                deck.on("pageerror",lambda error: errors.append(str(error)))
                deck.route("**/*",lambda route: route.continue_() if route.request.url.startswith(URL+"/") or route.request.url.startswith("data:") else route.abort())
                deck.goto(URL+"/present?lang="+lang)
                expect(deck.locator("html")).to_have_attribute("lang",lang)
                assert deck.locator(".brand-logo").evaluate("(el)=>el.complete && el.naturalWidth==420")
                expect(deck.locator("#evidence tbody tr")).to_have_count(3)
                assert deck.locator(".hero img").evaluate("(el)=>el.complete && el.naturalWidth>0")
                assert deck.locator("body").evaluate("(el)=>getComputedStyle(el).backgroundColor")=="rgb(248, 250, 247)"
                expect(deck.locator(".chart-row")).to_have_count(3)
                assert deck.locator(".hero").evaluate("(el)=>getComputedStyle(el).backgroundColor")=="rgb(7, 45, 41)"
                assert deck.evaluate("document.documentElement.scrollWidth <= innerWidth")
                expect(deck.locator(".case")).to_have_count(4)
                expect(deck.locator(".arch-node")).to_have_count(5)
                deck.locator("#arch-node-3 summary").click()
                expect(deck.locator("#arch-node-3 p")).to_be_visible()
                deck.locator("#architecture").screenshot(path=str(OUT/f"architecture-{lang}.png"))
                deck.locator("#arch-node-3 summary").click()
                deck.locator("#case-urgent summary").click()
                expect(deck.locator("#case-urgent")).to_have_attribute("open","")
                expect(deck.locator("#case-urgent .case-body")).to_be_visible()
                expect(deck.locator("#case-urgent .resource")).to_have_count(0)
                deck.locator("#case-urgent summary").click()
                deck.locator(".language a[lang=es]").click()
                expect(deck.locator("html")).to_have_attribute("lang","es")
                deck.goto(URL+"/present?lang="+lang)
                deck.screenshot(path=str(OUT/f"pitch-hero-{lang}.png"))
                deck.screenshot(path=str(OUT/f"pitch-{lang}.png"),full_page=True)
                deck.close()
                offline_path=(OUT/f"rutasana-pitch-{lang}.html").resolve()
                offline_path.write_text(render_presentation(lang,offline=True),encoding="utf-8")
                offline=browser.new_page(viewport={"width":320,"height":720},reduced_motion="reduce",offline=True)
                offline.goto(offline_path.as_uri())
                expect(offline.locator("#evidence tbody tr")).to_have_count(3)
                assert offline.locator(".brand-logo").evaluate("(el)=>el.complete && el.naturalWidth==420")
                assert offline.locator(".hero img").evaluate("(el)=>el.complete && el.naturalWidth>0")
                assert offline.evaluate("document.documentElement.scrollWidth <= innerWidth"), "offline deck overflow"
                offline.locator("#arch-node-2 summary").click()
                expect(offline.locator("#arch-node-2 p")).to_be_visible()
                assert offline.evaluate("document.documentElement.scrollWidth <= innerWidth")
                offline.locator("#case-quechua summary").click()
                expect(offline.locator("#case-quechua .case-body")).to_be_visible()
                assert offline.evaluate("document.documentElement.scrollWidth <= innerWidth")
                offline.screenshot(path=str(OUT/f"pitch-mobile-{lang}.png"),full_page=True)
                offline.close()
            # Test animated navigation separately from the reduced-motion screenshots.
            for path,section in (("/", "impact"),("/present?lang=en","architecture")):
                animated=browser.new_page(viewport={"width":1440,"height":900},reduced_motion="no-preference")
                animated.on("pageerror",lambda error: errors.append(str(error)))
                animated.goto(URL+path)
                expect(animated.locator(".motion-progress")).to_be_visible()
                animated.locator("header nav a[href='#"+section+"']").click()
                expect(animated.locator("header nav a[href='#"+section+"']")).to_have_attribute("aria-current","location",timeout=10000)
                assert animated.locator(".motion-progress").evaluate("(el)=>el.value>0")
                assert animated.evaluate("document.documentElement.scrollWidth <= innerWidth")
                animated.emulate_media(reduced_motion="reduce")
                expect(animated.locator(".motion-progress")).to_be_hidden()
                assert animated.evaluate("getComputedStyle(document.documentElement).scrollBehavior")=="auto"
                animated.close()
            assert not errors, errors
            browser.close()
        (OUT/"benchmark.json").write_text(json.dumps(report(),ensure_ascii=False,indent=2),encoding="utf-8")
        (OUT/"challenge.json").write_text(json.dumps(stress_report(),ensure_ascii=False,indent=2),encoding="utf-8")
        (OUT/"candidate-comparison.json").write_text(json.dumps(candidate_report(),ensure_ascii=False,indent=2),encoding="utf-8")
        performance=measure(URL)
        (OUT/"performance.json").write_text(json.dumps(performance,indent=2),encoding="utf-8")
        print("PERFORMANCE_JSON "+json.dumps(performance,sort_keys=True))
        print("Browser smoke: desktop/mobile, live metrics, insurance sources, escalation, abstention, reduced motion, overflow and JS errors: PASS")
    finally:
        server.terminate()
        server.wait(timeout=10)

if __name__=="__main__":
    main()
