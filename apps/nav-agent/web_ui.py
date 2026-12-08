"""Self-contained web demo assets, packaged as Python modules for serverless."""
from motion import CSS as MOTION_CSS, JS as MOTION_JS

HTML = """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="RutaSana AI: research prototype for health system navigation."><title>RutaSana AI | Andean Health Lab</title><link rel="icon" type="image/webp" href="/assets/brand-icon.webp"><link rel="stylesheet" href="/assets/site.css"><script defer src="/assets/site.js"></script></head>
<body><progress class="motion-progress" max="100" value="0" hidden aria-hidden="true"></progress><a class="skip" href="#main">Saltar al contenido</a>
<header><a class="brand" href="/"><img class="brand-logo" src="/assets/brand-logo.webp" width="420" height="119" alt="RutaSana AI — Andean Health Lab"></a><nav aria-label="Principal"><a href="#demo">Demo</a><a href="#ask">Pregunta</a><a href="#evidence">Evidencia</a><a href="#challenge">Robustez</a><a href="#impact">Impacto</a><a href="/present">Pitch / EN</a><a href="/docs">API</a></nav></header>
<main id="main" tabindex="-1"><div class="shell">
<section class="hero"><div class="hero-copy"><span class="eyebrow"><span class="dot"></span> HSIL 2027 / AREQUIPA, PERÚ</span><h1>Un sistema de salud.<br> <em>Un camino más claro.</em></h1><p>IA para orientar trámites sanitarios, reducir la incertidumbre y conectar a las personas con información oficial.</p><a class="primary" href="#demo">Explorar demostración <span aria-hidden="true">↗</span></a><p class="micro">Prototipo de investigación · Solo escenarios ficticios · No brinda diagnóstico</p></div>
<figure class="visual art-hero"><img src="/assets/hero.webp" width="320" height="180" alt="Cubo médico verde conectado con nodos de seguro, inteligencia artificial y salud" decoding="async" fetchpriority="high"><figcaption class="visual-caption"><span>01 / CARE NAVIGATION</span><span>CONCEPTO VISUAL</span></figcaption></figure></section>
<div class="strip"><div><b>32%</b><span>Acudió primero a atención primaria SIS/EsSalud en 2022 · <a href="https://www.oecd.org/es/publications/estudios-de-la-ocde-sobre-los-sistemas-de-salud-peru-2025_262a739e-es/full-report/access-and-quality-of-care-in-peru-s-healthcare-system_2304ea07.html">OCDE</a></span></div><div><b>3</b><span>Rutas de aseguramiento en la demo</span></div><div><b>0</b><span>Proveedores externos de IA en esta versión</span></div></div>
<section id="demo" class="section"><span class="eyebrow">01 / INTERACTIVE LAB</span><h2>Explora una ruta de atención</h2><p>Selecciona un escenario predefinido. No introduzcas datos reales. La IA reconoce intenciones administrativas y puede abstenerse.</p>
<ol class="journey" aria-label="Pasos de la demostración"><li id="step-insurance"><b>1</b><span>Elige tu seguro</span></li><li id="step-need"><b>2</b><span>Selecciona qué necesitas</span></li><li id="step-result"><b>3</b><span>Consulta la ruta</span></li></ol><div class="demo-grid"><form id="scenario-form" class="panel"><label for="insurance">1. ¿Qué seguro tienes?</label><select id="insurance"><option value="SIS">SIS</option><option value="EsSalud">EsSalud</option><option value="private">Privado</option></select><label for="scenario">2. ¿Qué necesitas hacer? (ficticio)</label><select id="scenario"><option value="coverage">Consultar afiliación</option><option value="appointment">Solicitar una cita</option><option value="referral">Solicitar referencia</option><option value="facility">Encontrar establecimiento</option><option value="outside">Consulta fuera de alcance</option><option value="quechua">Quechua sin validar</option><option value="urgent">Alarma explícita simulada</option></select><button class="primary" type="submit" id="run">Consultar ruta <span aria-hidden="true">→</span></button><button type="button" class="secondary" id="reset-demo">Reiniciar demostración</button><p class="micro">Sin texto libre, registros clínicos ni claves de API.</p></form>
<div class="panel result" id="result" role="region" aria-label="Resultado de orientación"><span class="pill" id="result-status" role="status" aria-live="polite">LISTO</span><h3 id="result-title" tabindex="-1">Tu ruta, paso a paso.</h3><p id="result-query">Elige un caso para ver cómo funciona el motor.</p><p id="result-message"></p><ol id="route-steps" class="route-steps" hidden></ol><details id="result-technical" hidden><summary>¿Cómo funciona la IA?</summary><p id="result-score" class="micro"></p></details><a id="result-source" hidden rel="noopener noreferrer" target="_blank">Consultar sitio oficial ↗</a><aside id="source-evidence" class="source-evidence" hidden aria-label="Evidencia de orientación"><span class="eyebrow">FUENTE OFICIAL</span><p id="source-publisher"></p><p id="source-scope" class="micro"></p><a id="source-direct" target="_blank" rel="noopener noreferrer">Abrir recurso oficial ↗</a><p class="micro">Revisión del equipo pendiente. No ingreses datos personales en RutaSana.</p></aside></div></div></section>
<section id="ask" class="section"><span class="eyebrow">NUEVO / ASK LAB · EXPERIMENTAL</span><h2>Pregunta con tus palabras</h2><p>Un modelo entrenado por el equipo, sin servicios de IA externos, reconoce qué necesitas y te lleva a la fuente oficial. Antes de analizar se borran DNI, nombres, teléfonos y direcciones; no se guarda nada.</p><div class="demo-grid"><form id="ask-form" class="panel"><label for="ask-text">¿Qué necesitas saber?</label><textarea id="ask-text" name="question" maxlength="280" rows="4" required placeholder="Ej.: no tengo seguro y trabajo por mi cuenta, ¿cómo me afilio?"></textarea><label for="ask-insurance">Tu seguro (opcional)</label><select id="ask-insurance"><option value="unknown">No sé / ninguno</option><option value="SIS">SIS</option><option value="EsSalud">EsSalud</option><option value="private">Privado / EPS</option></select><button class="primary" type="submit" id="ask-run">Preguntar <span aria-hidden="true">→</span></button><p class="micro">No escribas tu DNI, nombre, dirección ni síntomas. No reemplaza al personal de salud. Emergencias: 106 (SAMU).</p><div class="ask-examples" role="group" aria-label="Preguntas de ejemplo"><button type="button" class="chip" data-example="¿Cómo sé si tengo SIS?">¿Tengo SIS?</button><button type="button" class="chip" data-example="No tengo seguro y trabajo por mi cuenta, ¿cómo me aseguro?">¿Cómo me aseguro?</button><button type="button" class="chip" data-example="¿Dónde hay un centro de salud en Cerro Colorado?">¿Dónde me atiendo?</button><button type="button" class="chip" data-example="¿Cómo saco una cita en EsSalud?">Pedir una cita</button></div><p id="ask-evidence" class="micro">Cargando evidencia del modelo…</p></form><div class="panel result" id="ask-result" role="region" aria-label="Respuesta del modelo entrenado"><span class="pill" id="ask-status" role="status" aria-live="polite">LISTO</span><h3 id="ask-title" tabindex="-1">Tu respuesta aparecerá aquí.</h3><p id="ask-message">Escribe una pregunta o elige un ejemplo.</p><p id="ask-privacy" class="micro ask-privacy" hidden></p><ol id="ask-steps" class="route-steps" hidden></ol><ul id="ask-options" class="ask-options" hidden></ul><ul id="ask-suggestions" class="ask-examples" hidden aria-label="Prueba con"></ul><details id="ask-technical" hidden><summary>¿Cómo decidió el modelo?</summary><p id="ask-model" class="micro"></p></details></div></div></section>
<section class="concept-section" aria-labelledby="concept-heading"><figure class="concept-art"><img src="/assets/concept.webp" width="224" height="126" loading="lazy" decoding="async" alt="Concepto tridimensional de una tarjeta de navegación junto a un cubo médico y una ruta luminosa"><figcaption>Ilustración conceptual · No es una interfaz interactiva</figcaption></figure><div><span class="eyebrow">DESIGN LAB / 3D</span><h2 id="concept-heading">Tecnología que guía, no que complica.</h2><p>La dirección visual combina materiales translúcidos, rutas y señales sanitarias. La experiencia real mantiene controles simples, texto claro y fuentes oficiales.</p><a href="#demo">Volver a la demostración funcional</a></div></section><section id="evidence" class="section"><span class="eyebrow">02 / EVIDENCE LAB</span><h2>Medimos antes de prometer.</h2><p>Benchmark sintético de desarrollo, no independiente ni clínico. Comparación de IA estadística (TF-IDF) y reglas simples. Los datos se calculan en el backend.</p><div id="metrics" class="metrics" aria-live="polite"><p>Cargando resultados…</p></div><div class="panel"><div class="evidence-head"><h3>Comparación de métodos</h3><a href="/api/metrics" target="_blank" rel="noopener noreferrer">Ver evidencia JSON ↗</a></div><div class="table-wrap"><table><thead><tr><th scope="col">Métrica</th><th scope="col">IA local</th><th scope="col">Reglas</th></tr></thead><tbody id="compare"><tr><td colspan="3">Cargando…</td></tr></tbody></table></div><p id="gate" class="micro"></p><p class="micro">El puntaje de similitud no es probabilidad de éxito. El control de alarma solo comprueba la ruta explícita simulada. Todavía no existe evaluación con pacientes.</p></div></section>
<section id="challenge" class="section"><span class="eyebrow">03 / ROBUSTNESS LAB</span><h2>También medimos los fallos.</h2><p>Prueba de estrés sintética de 90 casos: 60 intenciones administrativas y 30 fuera de alcance, con ambigüedad, errores de escritura y solicitudes clínicas no admitidas. No es una prueba clínica ni independiente.</p><div class="panel"><div class="evidence-head"><h3>Generalización y abstención</h3><a href="/api/metrics/challenge" target="_blank" rel="noopener noreferrer">Evidencia JSON ↗</a></div><div class="table-wrap"><table><thead><tr><th scope="col">Métrica</th><th scope="col">IA local</th><th scope="col">Reglas</th></tr></thead><tbody id="challenge-compare"><tr><td colspan="3">Cargando…</td></tr></tbody></table></div><p id="challenge-status" class="micro" role="status">Cargando evidencia…</p><p class="micro">La aceptación indebida es una señal de riesgo, no una medida de seguridad clínica. La demo sigue limitada a escenarios predefinidos; no permite consultas libres.</p></div></section><section id="impact" class="section"><span class="eyebrow">04 / IMPACT LAB</span><h2>¿Qué valor podría generar RutaSana?</h2><p>Simula el impacto administrativo de un flujo habitual frente a uno propuesto. Todos los supuestos iniciales son inventados; no son resultados del piloto ni predicciones clínicas.</p><div class="impact-grid"><form class="panel impact-form" id="impact-form"><label for="monthly-tasks">Tareas intentadas por mes</label><input id="monthly-tasks" name="monthly_tasks" type="number" min="1" max="100000" step="1" value="1000" required><fieldset><legend>Flujo habitual</legend><label for="baseline-success">Tareas resueltas (%)</label><input id="baseline-success" name="baseline_success_pct" type="number" min="0" max="100" step="1" value="60" required><label for="baseline-minutes">Minutos por tarea intentada</label><input id="baseline-minutes" name="baseline_minutes" type="number" min="1" max="180" step="1" value="20" required><label for="baseline-cost">Costo operativo mensual (S/)</label><input id="baseline-cost" name="baseline_cost_pen" type="number" min="0" max="10000000" step="1" value="300" required></fieldset><fieldset><legend>Flujo propuesto</legend><label for="proposed-success">Tareas resueltas (%)</label><input id="proposed-success" name="proposed_success_pct" type="number" min="0" max="100" step="1" value="75" required><label for="proposed-minutes">Minutos por tarea intentada</label><input id="proposed-minutes" name="proposed_minutes" type="number" min="1" max="180" step="1" value="14" required><label for="proposed-cost">Costo operativo mensual (S/)</label><input id="proposed-cost" name="proposed_cost_pen" type="number" min="0" max="10000000" step="1" value="500" required></fieldset><button class="primary" id="impact-run" type="submit">Calcular escenario <span aria-hidden="true">↗</span></button><button class="secondary" id="impact-reset" type="reset">Restaurar supuestos</button></form><div class="panel impact-result"><span class="pill">PROYECCIÓN HIPOTÉTICA</span><h3>Valor potencial mensual</h3><p id="impact-status" role="status">Calcula el escenario para ver la comparación.</p><div id="impact-output" hidden><div class="impact-kpis"><div><strong id="impact-extra"></strong><span>Tareas resueltas adicionales</span></div><div><strong id="impact-hours"></strong><span>Horas de tareas liberadas</span></div><div><strong id="impact-cost"></strong><span>Gasto operativo incremental (S/)</span></div></div><div class="table-wrap"><table><thead><tr><th scope="col">Métrica</th><th scope="col">Habitual</th><th scope="col">Propuesto</th></tr></thead><tbody id="impact-compare"></tbody></table></div><p id="impact-delta" class="micro"></p></div><details><summary>Metodología y límites</summary><p>Resoluciones = tareas × tasa de éxito. Horas = tareas × minutos / 60. Costo unitario = costo total / resoluciones. Las horas no equivalen a ahorro de caja; las tareas no equivalen a pacientes únicos. Si no hay resoluciones, el costo unitario no está definido. No se estima ROI ni se atribuye causalidad.</p></details></div></div></section><section class="section"><span class="eyebrow">05 / RESPONSIBLE AI</span><h2>Diseñado para generar confianza.</h2><div class="principles"><article class="panel"><b>01</b><h3>Fuentes oficiales</h3><p>Enlaces de aseguradores; la cobertura y disponibilidad local no están verificadas.</p></article><article class="panel"><b>02</b><h3>Privacidad</h3><p>Sin almacenamiento de historias clínicas ni llamadas a modelos externos.</p></article><article class="panel"><b>03</b><h3>Supervisión humana</h3><p>Sin diagnóstico ni triaje. Quechua y reglas clínicas requieren validación.</p></article></div></section>
</div></main><footer><span>RutaSana AI · Andean Health Lab · Proyecto independiente para HSIL 2027</span><span>Investigación, no atención médica.</span></footer></body></html>"""

CSS = """
:root{color-scheme:light;--ink:#142e2d;--muted:#496460;--green:#087f71;--deep:#065d53;--paper:#f4f9f6;--line:#d7e5df;--white:#fff}*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 system-ui,-apple-system,Segoe UI,sans-serif}a{color:var(--deep)}a:focus-visible,button:focus-visible,select:focus-visible{outline:3px solid #a54f02;outline-offset:4px}.skip{position:absolute;left:-9999px}.skip:focus{left:12px;top:12px;z-index:20;background:white;padding:12px}header{display:flex;align-items:center;justify-content:space-between;max-width:1200px;margin:auto;padding:24px 32px;gap:20px}nav{display:flex;gap:24px;flex-wrap:wrap}nav a,.brand{text-decoration:none;font-weight:650}.brand{display:flex;align-items:center;gap:10px;font-size:22px;line-height:1.1;color:var(--ink)}.brand small{display:block;font-size:9px;letter-spacing:.16em;margin-top:5px;color:var(--muted)}.mark{background:var(--deep);color:white;border-radius:12px;padding:10px;font-size:26px}.accent{color:var(--green)}.shell{max-width:1200px;padding:0 32px;margin:auto}.hero{display:grid;grid-template-columns:1.1fr 1fr;gap:24px;align-items:center;padding:65px 0 52px}.eyebrow{font-size:11px;font-weight:800;letter-spacing:.15em;color:var(--deep)}.dot{display:inline-block;width:9px;height:9px;border-radius:50%;background:#087f71;margin-right:6px}h1,h2,h3,p{margin-top:0}h1{font-size:clamp(42px,5.3vw,76px);line-height:1.04;letter-spacing:-.055em;margin:20px 0}h1 em{font-style:normal;color:var(--green)}.hero-copy>p{max-width:520px;font-size:18px;color:var(--muted)}.primary{display:inline-flex;justify-content:space-between;align-items:center;gap:24px;background:var(--deep);color:white;border:0;border-radius:12px;padding:15px 22px;text-decoration:none;font:inherit;font-weight:700;cursor:pointer;min-height:48px}.primary:hover{background:#03483f}.primary:disabled{opacity:.65;cursor:wait}.micro,.hero-copy .micro{font-size:12px;color:var(--muted);margin:14px 0 0}.visual{min-height:370px;height:100%;border-radius:30px;position:relative;overflow:hidden;background:radial-gradient(ellipse at 50% 44%,#206b61,#062c2c 75%);perspective:800px;isolation:isolate;display:grid;place-items:center}.floor{position:absolute;inset:30% -45% -45%;background-image:linear-gradient(#69d3b42b 1px,transparent 1px),linear-gradient(90deg,#69d3b42b 1px,transparent 1px);background-size:32px 32px;transform:rotateX(65deg);mask-image:radial-gradient(ellipse,black,transparent 72%)}.orbital{width:250px;height:250px;position:relative;transform-style:preserve-3d;display:grid;place-items:center}.ring{position:absolute;width:240px;height:240px;border:1px solid #a9f7dc90;border-radius:50%;box-shadow:0 0 28px #5fffd12b;transform-style:preserve-3d}.r1{transform:rotateX(66deg) rotateY(-20deg)}.r2{transform:rotateY(68deg) rotateZ(24deg)}.r3{transform:rotateX(-30deg) rotateY(36deg);animation:orbit 17s linear infinite}.core{width:118px;height:118px;display:grid;place-items:center;border-radius:36px;color:#e4fff6;background:linear-gradient(145deg,#45bea4,#086051);box-shadow:12px 18px 0 #054c43,18px 24px 45px #001f21b0,inset 0 0 0 1px #b8ffe4a0;font-size:70px;transform:rotateX(12deg) rotateY(-15deg)}.node{position:absolute;padding:10px 15px;background:#f3fff5;color:#135147;border:1px solid #b4e2d1;border-radius:12px;font-size:13px;font-weight:800;box-shadow:5px 9px 18px #001e22a0}.n1{top:10px;left:8px}.n2{top:42px;right:-12px}.n3{bottom:9px;right:20px}.visual-caption{position:absolute;bottom:15px;left:20px;right:20px;display:flex;justify-content:space-between;gap:5px;color:#d3eee6;font-size:9px;letter-spacing:.08em}.strip{display:grid;grid-template-columns:1.5fr 1fr 1fr;border:1px solid var(--line);background:white;border-radius:18px}.strip>div{padding:20px 24px;display:flex;gap:14px;align-items:center}.strip>div+div{border-left:1px solid var(--line)}.strip b{font-size:32px;letter-spacing:-.04em;color:var(--deep)}.strip span{font-size:13px;color:var(--muted)}.section{padding:62px 0 0;scroll-margin-top:16px}.section h2{font-size:clamp(27px,4vw,42px);line-height:1.16;letter-spacing:-.035em;margin:10px 0}.section>p{max-width:720px;color:var(--muted)}.demo-grid{display:grid;grid-template-columns:1fr 1.15fr;gap:20px}.panel{background:white;border:1px solid var(--line);border-radius:20px;padding:24px;box-shadow:0 6px 28px #143a2e08;min-width:0}.panel h3{margin:10px 0;font-size:21px}.panel p{color:var(--muted)}label{display:block;font-weight:700;margin:0 0 8px}select{width:100%;border:1px solid #9ab6ad;border-radius:10px;background:white;color:var(--ink);padding:12px;font:inherit;margin-bottom:18px;min-height:48px}form button{width:100%}.result{background:#eaf5f0;min-height:250px}.pill{display:inline-block;font-size:10px;font-weight:800;letter-spacing:.08em;color:var(--deep);border:1px solid #9bbeb1;border-radius:30px;padding:5px 10px}.result a{font-weight:700}.metrics,.principles{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-bottom:16px}.metric{background:white;border:1px solid var(--line);border-radius:16px;padding:20px}.metric b{display:block;color:var(--deep);font-size:36px;letter-spacing:-.04em}.metric span{color:var(--muted);font-size:13px}.table-wrap{overflow-x:auto}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}th,td{text-align:left;padding:11px 8px;border-bottom:1px solid var(--line)}.principles b{color:var(--green);font-size:13px}footer{max-width:1200px;margin:60px auto 0;padding:25px 32px;border-top:1px solid var(--line);font-size:12px;color:var(--muted);display:flex;justify-content:space-between;gap:15px}@keyframes orbit{to{transform:rotateX(-30deg) rotateY(396deg)}}@media(max-width:800px){.hero,.demo-grid{grid-template-columns:1fr}.hero{padding:32px 0}.visual{min-height:300px}.strip{grid-template-columns:1fr}.strip>div+div{border-left:0;border-top:1px solid var(--line)}.metrics,.principles{grid-template-columns:1fr}header,.shell,footer{padding-left:18px;padding-right:18px}header{flex-wrap:wrap}nav{gap:18px}footer{flex-direction:column}.section{padding-top:44px}}@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;scroll-behavior:auto!important}}
.art-hero{margin:0;min-height:320px;aspect-ratio:16/10;display:block;background:#062c2c}.art-hero img{width:100%;height:100%;position:absolute;inset:0;object-fit:cover;object-position:72% center}.art-hero .visual-caption{background:#062c2ce8;padding:8px 12px;border-radius:8px}.journey{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;padding:0;margin:24px 0 16px;list-style:none}.journey li{display:flex;align-items:center;gap:10px;font-size:13px;font-weight:700;color:var(--deep)}.journey b{display:grid;place-items:center;border-radius:50%;width:32px;height:32px;flex:none;background:#dcefe7;color:var(--deep)}.concept-section{display:grid;grid-template-columns:1fr 1fr;align-items:center;gap:28px;margin-top:40px;padding:24px;border:1px solid var(--line);border-radius:20px;background:#fff}.concept-art{margin:0;min-width:0}.concept-art img{display:block;width:100%;height:auto;border-radius:14px;background:#062c2c}.concept-art figcaption{font-size:12px;color:var(--muted);margin-top:8px}.concept-section h2{font-size:28px;line-height:1.2;margin:10px 0}.concept-section p{color:var(--muted)}@media(max-width:800px){.art-hero{min-height:220px;aspect-ratio:16/9}.concept-section{grid-template-columns:1fr;gap:16px;padding:18px}.journey{grid-template-columns:1fr;gap:8px}}
[hidden]{display:none!important}.secondary{width:100%;border:1px solid var(--line);background:transparent;color:var(--deep);font:inherit;font-weight:650;padding:11px 14px;border-radius:10px;margin-top:10px;cursor:pointer;min-height:44px}.secondary:hover{background:#eaf5f0}.journey li[aria-current="step"] b{background:var(--deep);color:white;box-shadow:0 0 0 4px #cfe9df}.journey li[data-done="true"] b{background:#c4e6d6;color:#064e3b}.route-steps{list-style:none;padding:0;margin:16px 0;counter-reset:route}.route-steps li{counter-increment:route;position:relative;padding:10px 10px 10px 44px;border-left:2px solid #a4cfbd;margin-left:12px;color:var(--ink)}.route-steps li::before{content:counter(route);position:absolute;left:-13px;top:8px;background:#fff;color:var(--deep);border:1px solid #98c5b2;width:24px;height:24px;border-radius:50%;display:grid;place-items:center;font-size:12px;font-weight:800}.route-steps li:last-child{border-color:transparent}.result[data-state="urgent"]{background:#fff4e8;border-color:#b97740}.result[data-state="abstain"]{background:#fffdf3;border-color:#b8a76b}.result details{border-top:1px solid var(--line);padding-top:10px;margin:12px 0}.result summary{cursor:pointer;color:var(--deep);font-size:14px;font-weight:700}.evidence-head{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px}.evidence-head a{font-size:13px;font-weight:650}summary:focus-visible{outline:3px solid #a54f02;outline-offset:4px}
.source-evidence{border:1px solid #a4cfbd;background:#fff;border-radius:14px;margin-top:18px;padding:16px}.source-evidence p{margin:8px 0}.source-evidence #source-publisher{font-weight:700;color:var(--ink)}.source-evidence a{font-size:14px}
#result-title:focus-visible,#main:focus-visible{outline:3px solid #a54f02;outline-offset:4px}.brand,.primary,.secondary{overflow-wrap:anywhere}nav a{display:inline-flex;align-items:center;min-height:44px}.visual-caption{flex-wrap:wrap}.table-wrap{max-width:100%}@media(max-width:380px){header,.shell,footer{padding-left:12px;padding-right:12px}.panel{padding:16px}.hero h1{font-size:clamp(34px,10vw,42px)}.strip>div{padding:14px}.concept-section{padding:12px}.metric{padding:14px}.journey{gap:6px}}
/* Preserve reflow: allow grid tracks to shrink below intrinsic content widths. */
.hero,.demo-grid,.concept-section,.strip,.journey,.metrics,.principles{min-width:0}.hero>*,.demo-grid>*,.concept-section>*,.strip>*,.journey>*,.metrics>*,.principles>*{min-width:0;max-width:100%}.shell{width:100%;min-width:0}.art-hero{width:100%;max-width:100%;height:auto}.concept-art img{max-width:100%}.panel,select,.primary,.secondary,.source-evidence{max-width:100%;min-width:0}.panel,.metric,.strip span,.evidence-head,.source-evidence{overflow-wrap:anywhere}.table-wrap{width:100%;min-width:0;max-width:100%;overflow-x:auto}table{min-width:260px}nav{min-width:0;max-width:100%}@media(max-width:800px){.hero,.demo-grid,.concept-section,.strip,.journey,.metrics,.principles{grid-template-columns:minmax(0,1fr)}.art-hero{height:auto;min-height:220px}.primary{gap:10px}.visual-caption{left:10px;right:10px}.panel th,.panel td{padding:8px 5px}.section h2{overflow-wrap:anywhere}}
.impact-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:20px;align-items:start}.impact-form fieldset{min-width:0;border:1px solid var(--line);border-radius:12px;padding:14px;margin:0 0 16px}.impact-form legend{font-weight:750;color:var(--deep);padding:0 6px}.impact-form input{display:block;width:100%;min-width:0;max-width:100%;font:inherit;color:var(--ink);background:white;border:1px solid #9ab6ad;border-radius:10px;padding:10px;min-height:44px;margin:0 0 12px}.impact-form input:focus-visible{outline:3px solid #a54f02;outline-offset:3px}.impact-kpis{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:18px 0}.impact-kpis>div{padding:12px;background:#eaf5f0;border-radius:12px;min-width:0;overflow-wrap:anywhere}.impact-kpis strong{display:block;color:var(--deep);font-size:clamp(20px,3vw,32px);line-height:1.15;letter-spacing:-.04em}.impact-kpis span{font-size:12px;color:var(--muted)}.impact-result details{border-top:1px solid var(--line);padding-top:12px;margin-top:16px}.impact-result summary{cursor:pointer;font-weight:700;color:var(--deep)}@media(max-width:800px){.impact-grid{grid-template-columns:minmax(0,1fr)}.impact-kpis{grid-template-columns:minmax(0,1fr)}}
.brand-logo{display:block;width:220px;max-width:100%;height:auto;object-fit:contain}.brand{max-width:100%;min-width:0;flex-shrink:1}@media(max-width:380px){.brand-logo{width:195px}}
#ask textarea{display:block;width:100%;min-width:0;max-width:100%;font:inherit;color:var(--ink);background:white;border:1px solid #9ab6ad;border-radius:10px;padding:12px;margin:0 0 18px;resize:vertical;min-height:110px}#ask textarea:focus-visible{outline:3px solid #a54f02;outline-offset:3px}.ask-examples{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 0;padding:0;list-style:none}.chip,form .chip{width:auto;border:1px solid #9bbeb1;background:#fff;color:var(--deep);border-radius:999px;padding:8px 14px;font:inherit;font-size:14px;font-weight:650;cursor:pointer;min-height:44px;max-width:100%;overflow-wrap:anywhere}.chip:hover{background:#eaf5f0}.chip:focus-visible{outline:3px solid #a54f02;outline-offset:3px}.ask-options{list-style:none;padding:0;margin:16px 0;display:grid;gap:12px}.ask-options li{background:#fff;border:1px solid #a4cfbd;border-radius:14px;padding:14px;min-width:0;overflow-wrap:anywhere}.ask-options strong{display:block;color:var(--ink)}.ask-options p{margin:6px 0}.ask-options a{font-weight:700;font-size:14px}.ask-privacy{background:#fffdf3;border:1px solid #d8c98f;border-radius:10px;padding:8px 10px;overflow-wrap:anywhere}#ask-result details{border-top:1px solid var(--line);padding-top:10px;margin:12px 0}#ask-result summary{cursor:pointer;color:var(--deep);font-size:14px;font-weight:700}
"""

CSS += MOTION_CSS

JS = """
'use strict';
const $ = id => document.getElementById(id);
const pct = x => x == null ? '—' : (100*x).toFixed(0)+'%';
const titles = {coverage:'Verificación de afiliación',appointment:'Solicitud de cita',referral:'Referencia sanitaria',facility:'Ubicación de establecimiento',abstain:'Necesita revisión humana',urgent_example:'Alarma simulada'};
const evidenceAllowed=new Set(["https://www.gob.pe/97742-plataforma-conect-sis-servicio-de-consulta-en-linea","https://www.gob.pe/sis","https://www.essalud.gob.pe/consultas-en-linea/","https://www.essalud.gob.pe/","https://www.gob.pe/establecimientosdesalud","https://www.gob.pe/susalud"]);
const allowed = new Set(['https://www.gob.pe/sis','https://www.essalud.gob.pe/','https://www.gob.pe/susalud']);
let requestVersion=0;
let pending=null;
const routeCopy={
 coverage:['Identifica tu asegurador.','Consulta su canal oficial de afiliación.','Confirma la vigencia con personal autorizado.'],
 appointment:['Identifica tu asegurador o establecimiento.','Consulta el canal oficial de citas.','Confirma los requisitos con el establecimiento.'],
 referral:['Consulta al establecimiento de origen.','Pregunta por el procedimiento de referencia.','Confirma los requisitos con el asegurador.'],
 facility:['Identifica tu asegurador.','Consulta qué establecimiento te corresponde.','Confirma ubicación y disponibilidad por un canal oficial.']
};
function progress(current){
 const ids=['step-insurance','step-need','step-result'];
 ids.forEach((id,i)=>{const el=$(id);el.removeAttribute('aria-current');el.dataset.done=String(i<current);if(i===current)el.setAttribute('aria-current','step');});
}
function clearResult(current=0){
 $('result').dataset.state='ready';$('result-status').textContent='LISTO';
 $('result-title').textContent='Tu ruta, paso a paso.';$('result-query').textContent='Elige un caso para ver cómo funciona el motor.';
 $('result-message').textContent='';$('result-score').textContent='';
 $('result-source').hidden=true;$('result-source').removeAttribute('href');
 $('source-evidence').hidden=true;$('source-direct').removeAttribute('href');$('source-publisher').textContent='';$('source-scope').textContent='';
 $('route-steps').replaceChildren();$('route-steps').hidden=true;$('result-technical').hidden=true;$('result-technical').open=false;
 progress(current);
}
function invalidate(current){
 requestVersion++;if(pending){pending.abort();pending=null;}
 $('run').disabled=false;clearResult(current);
}
$('insurance').addEventListener('change',()=>invalidate(1));
$('scenario').addEventListener('change',()=>invalidate(1));
$('reset-demo').addEventListener('click',()=>{$('scenario-form').reset();invalidate(0);$('insurance').focus();});
$('scenario-form').addEventListener('submit', async e => {
 e.preventDefault();invalidate(2);
 const version=requestVersion;const controller=new AbortController();pending=controller;
 $('run').disabled=true;$('result-status').textContent='ANALIZANDO';
 $('result-title').textContent='Consultando escenario…';$('result-query').textContent='';
 const timeout=setTimeout(()=>controller.abort(),10000);
 try {
  const response=await fetch('/api/demo',{method:'POST',signal:controller.signal,headers:{'Content-Type':'application/json'},body:JSON.stringify({synthetic:true,scenario:$('scenario').value,insurance:$('insurance').value})});
  if(!response.ok)throw Error('request');
  const d=await response.json();if(version!==requestVersion)return;
  $('result').dataset.state=d.intent==='urgent_example'?'urgent':d.intent==='abstain'?'abstain':'answered';
  $('result-status').textContent=d.model_used?'IA LOCAL':'REGLA DE SEGURIDAD';
  $('result-title').textContent=titles[d.intent]||'Resultado';$('result-query').textContent='Caso ficticio: '+d.query;$('result-message').textContent=d.message;
  $('result-score').textContent=d.model_used?'Similitud léxica: '+pct(d.similarity)+' · No es probabilidad clínica.':'El motor estadístico no intervino.';
  $('result-technical').hidden=false;
  if(allowed.has(d.source)&&Object.hasOwn(routeCopy,d.intent)){
   for(const step of routeCopy[d.intent]){const li=document.createElement('li');li.textContent=step;$('route-steps').append(li);}
   $('route-steps').hidden=false;$('result-source').href=d.source;$('result-source').hidden=false;
   const ev=Array.isArray(d.evidence)?d.evidence[0]:null;
   if(ev&&evidenceAllowed.has(ev.url)){
    $('source-publisher').textContent=ev.publisher+' · '+ev.title;
    $('source-scope').textContent=ev.scope+' · '+(ev.specificity==='service'?'Servicio específico':'Orientación general')+' · Catálogo '+ev.catalog_version;
    $('source-direct').href=ev.url;$('source-evidence').hidden=false;
   }
  }
   $('result-title').focus({preventScroll:true});
 }catch{
  if(version!==requestVersion)return;
  clearResult(2);$('result-status').textContent='NO DISPONIBLE';$('result-title').textContent='No fue posible consultar la demo';$('result-query').textContent='Intenta nuevamente. No se ha generado una ruta.';
 }finally{clearTimeout(timeout);if(version===requestVersion){pending=null;$('run').disabled=false;}}
});
progress(0);
function cell(row,value){const td=document.createElement('td');td.textContent=value;row.append(td);}
async function loadMetrics(){
 try{
  const response=await fetch('/api/metrics');if(!response.ok)throw Error('metrics');const d=await response.json(),a=d.retrieval,b=d.keywords;
  $('metrics').replaceChildren();
  for(const [value,label] of [[pct(a.intent_accuracy),'Exactitud de intención ('+a.correct_in_scope+'/'+a.in_scope+')'],[pct(a.outside_abstention),'Abstención fuera de alcance ('+a.rejected_outside+'/'+a.outside+')'],[String(a.n),'Casos sintéticos de desarrollo']]){
    const el=document.createElement('div');el.className='metric';const bold=document.createElement('b');bold.textContent=value;const span=document.createElement('span');span.textContent=label;el.append(bold,span);$('metrics').append(el);
  }
  $('compare').replaceChildren();
  for(const [label,key] of [['Exactitud de intención','intent_accuracy'],['Cobertura','coverage'],['Exactitud selectiva','selective_accuracy'],['Abstención fuera de alcance','outside_abstention']]){
    const row=document.createElement('tr');cell(row,label);cell(row,pct(a[key]));cell(row,pct(b[key]));$('compare').append(row);
  }
  $('gate').textContent='Control explícito de alarma: '+d.explicit_urgent_gate.passed+'/'+d.explicit_urgent_gate.n+' combinaciones de asegurador e idioma. No mide detección de síntomas.';
 }catch{$('metrics').textContent='Métricas no disponibles.';$('compare').textContent='No se pudo cargar la comparación.';}
}
loadMetrics();
async function loadChallenge(){
 try{
  const response=await fetch('/api/metrics/challenge');if(!response.ok)throw Error('challenge');
  const d=await response.json(),a=d.retrieval,b=d.keywords;
  $('challenge-compare').replaceChildren();
  const show=m=>pct(m.value)+' ('+m.k+'/'+m.n+')';
  for(const [label,key] of [['Exactitud administrativa','in_scope_accuracy'],['Cobertura administrativa','in_scope_coverage'],['Exactitud selectiva global','global_selective_accuracy'],['Abstención fuera de alcance','outside_abstention'],['Aceptación indebida (menor es mejor)','outside_false_acceptance']]){
   const row=document.createElement('tr');cell(row,label);cell(row,show(a[key]));cell(row,show(b[key]));$('challenge-compare').append(row);
  }
  $('challenge-status').textContent='Corpus: '+d.n+' casos · '+d.version+' · Modelo sin ajuste sobre este conjunto.';
 }catch{$('challenge-status').textContent='No se pudo cargar la prueba de estrés.';}
}
loadChallenge();
const impactFormat=new Intl.NumberFormat('es-PE',{maximumFractionDigits:2});
const impactSigned=n=>n>0?'+'+impactFormat.format(n):impactFormat.format(n);
let impactVersion=0;
let impactPending=null;
function resetImpact(){
 impactVersion++;if(impactPending){impactPending.abort();impactPending=null;}
 $('impact-run').disabled=false;$('impact-output').hidden=true;$('impact-status').textContent='Calcula el escenario para ver la comparación.';
}
$('impact-form').addEventListener('input',resetImpact);
$('impact-form').addEventListener('reset',resetImpact);
$('impact-form').addEventListener('submit',async e=>{
 e.preventDefault();resetImpact();
 const version=impactVersion,controller=new AbortController();impactPending=controller;
 const data={synthetic:true};for(const [key,value] of new FormData(e.currentTarget))data[key]=Number(value);
 $('impact-run').disabled=true;$('impact-status').textContent='Calculando proyección…';
 const timer=setTimeout(()=>controller.abort(),10000);
 try{
  const response=await fetch('/api/impact',{method:'POST',signal:controller.signal,headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
  if(!response.ok)throw Error('impact');const d=await response.json();if(version!==impactVersion)return;
  $('impact-extra').textContent=impactSigned(d.delta.expected_additional_resolved_tasks);
  $('impact-hours').textContent=impactSigned(d.delta.task_hours_saved)+' h';
  $('impact-cost').textContent=impactSigned(d.delta.incremental_operating_cost_pen);
  $('impact-compare').replaceChildren();
  for(const [label,key] of [['Tareas resueltas esperadas','expected_resolved_tasks'],['Horas totales','total_task_hours'],['Costo por tarea resuelta (S/)','cost_per_resolved_task_pen']]){
   const row=document.createElement('tr');cell(row,label);cell(row,d.baseline[key]===null?'No definido':impactFormat.format(d.baseline[key]));cell(row,d.proposed[key]===null?'No definido':impactFormat.format(d.proposed[key]));$('impact-compare').append(row);
  }
  $('impact-delta').textContent='Diferencia de éxito: '+impactSigned(d.delta.success_percentage_points)+' puntos porcentuales. Reducción de tiempo: '+impactSigned(d.delta.time_reduction_pct)+'%.';
  $('impact-output').hidden=false;$('impact-status').textContent='Escenario calculado; resultados hipotéticos.';
 }catch{if(version===impactVersion)$('impact-status').textContent='No se pudo calcular. Revisa los supuestos e intenta nuevamente.';}
 finally{clearTimeout(timer);if(version===impactVersion){impactPending=null;$('impact-run').disabled=false;}}
});

const askStatus={safety:'REGLA DE SEGURIDAD',abstain:'SIN RESPUESTA SEGURA',answered:'MODELO ENTRENADO'};
const piiNames={dni:'DNI',name:'nombre',phone:'teléfono',email:'correo',address:'dirección',ruc:'RUC',number:'número'};
const officialHosts=new Set(['www.gob.pe','www.essalud.gob.pe']);
function officialUrl(value){try{const u=new URL(value);return u.protocol==='https:'&&officialHosts.has(u.hostname)?u.href:null;}catch{return null;}}
let askVersion=0,askPending=null;
function askClear(){
 $('ask-result').dataset.state='ready';$('ask-status').textContent='LISTO';
 $('ask-title').textContent='Tu respuesta aparecerá aquí.';$('ask-message').textContent='Escribe una pregunta o elige un ejemplo.';
 for(const id of ['ask-privacy','ask-steps','ask-options','ask-suggestions','ask-technical'])$(id).hidden=true;
 for(const id of ['ask-steps','ask-options','ask-suggestions'])$(id).replaceChildren();
 $('ask-privacy').textContent='';$('ask-model').textContent='';$('ask-technical').open=false;
}
function askInvalidate(){askVersion++;if(askPending){askPending.abort();askPending=null;}$('ask-run').disabled=false;}
function askExample(text){const b=document.createElement('button');b.type='button';b.className='chip';b.textContent=text;b.addEventListener('click',()=>{$('ask-text').value=text;$('ask-form').requestSubmit();});return b;}
for(const b of document.querySelectorAll('#ask-form [data-example]'))b.addEventListener('click',()=>{$('ask-text').value=b.dataset.example;$('ask-form').requestSubmit();});
$('ask-text').addEventListener('input',askInvalidate);
$('ask-form').addEventListener('submit',async e=>{
 e.preventDefault();askInvalidate();askClear();
 const question=$('ask-text').value.trim();if(!question){$('ask-text').focus();return;}
 const version=askVersion,controller=new AbortController();askPending=controller;
 $('ask-run').disabled=true;$('ask-status').textContent='ANALIZANDO';$('ask-title').textContent='Analizando tu pregunta…';$('ask-message').textContent='';
 const timer=setTimeout(()=>controller.abort(),15000);
 try{
  const response=await fetch('/api/ask',{method:'POST',signal:controller.signal,headers:{'Content-Type':'application/json'},body:JSON.stringify({synthetic:true,question,insurance:$('ask-insurance').value})});
  if(!response.ok)throw Error('ask');const d=await response.json();if(version!==askVersion)return;
  $('ask-result').dataset.state=d.status==='answered'?'answered':(d.gate==='emergency'||d.gate==='clinical')?'urgent':'abstain';
  $('ask-status').textContent=askStatus[d.status]||'RESULTADO';$('ask-title').textContent=d.title;$('ask-message').textContent=d.message;
  if(Array.isArray(d.pii_removed)&&d.pii_removed.length){
   $('ask-privacy').textContent='Borramos de tu pregunta: '+d.pii_removed.map(k=>piiNames[k]||k).join(', ')+'. No se guardó nada. Pregunta analizada: «'+d.question_redacted+'»';$('ask-privacy').hidden=false;
  }
  if(Array.isArray(d.steps)&&d.steps.length){for(const s of d.steps){const li=document.createElement('li');li.textContent=s;$('ask-steps').append(li);}$('ask-steps').hidden=false;}
  if(Array.isArray(d.options)){
   for(const o of d.options){
    const url=officialUrl(o.url);if(!url)continue;
    const li=document.createElement('li'),strong=document.createElement('strong'),meta=document.createElement('span'),p=document.createElement('p'),a=document.createElement('a');
    strong.textContent=o.title;meta.className='micro';meta.textContent=o.publisher+(o.page_updated?' · página actualizada '+o.page_updated:'');
    p.textContent=o.detail;a.href=url;a.target='_blank';a.rel='noopener noreferrer';a.textContent='Abrir fuente oficial ↗';
    li.append(strong,meta,p,a);$('ask-options').append(li);
   }
   $('ask-options').hidden=!$('ask-options').children.length;
  }
  if(Array.isArray(d.suggestions)&&d.suggestions.length){for(const s of d.suggestions){const li=document.createElement('li');li.append(askExample(s));$('ask-suggestions').append(li);}$('ask-suggestions').hidden=false;}
  const m=d.model||{};
  $('ask-model').textContent=m.used?'Modelo '+m.version+' · intención propuesta: '+m.candidate+' · confianza '+pct(m.confidence)+' (umbral '+pct(m.threshold)+')'+(Array.isArray(m.top_terms)&&m.top_terms.length?' · palabras decisivas: '+m.top_terms.join(', '):'')+'. La confianza no es una probabilidad clínica.':'Regla de seguridad previa: el modelo no intervino.';
  $('ask-technical').hidden=false;$('ask-title').focus({preventScroll:true});
 }catch{
  if(version!==askVersion)return;
  askClear();$('ask-status').textContent='NO DISPONIBLE';$('ask-title').textContent='No fue posible responder';$('ask-message').textContent='Intenta nuevamente en unos segundos.';
 }finally{clearTimeout(timer);if(version===askVersion){askPending=null;$('ask-run').disabled=false;}}
});
async function loadModelEvidence(){
 try{
  const response=await fetch('/api/metrics/model');if(!response.ok)throw Error('model');
  const d=await response.json(),h=d.heldout;
  $('ask-evidence').textContent='Evidencia del modelo '+d.version+': '+h.correct_in_scope+'/'+h.in_scope+' intenciones correctas y '+h.rejected_outside+'/'+h.outside+' preguntas fuera de tema rechazadas, en un conjunto reservado de '+d.corpus.heldout+' frases escritas por el desarrollador (no es validación independiente).';
 }catch{$('ask-evidence').textContent='Evidencia del modelo no disponible.';}
}
loadModelEvidence();
"""

JS += MOTION_JS
