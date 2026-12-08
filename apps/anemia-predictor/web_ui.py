"""Server-rendered page. Every figure comes from the evidence JSON files; nothing is typed in by hand.

CSP-friendly: no inline scripts or style attributes. Charts are SVG/HTML with a table view each.
Colours follow a validated palette (slot-1 blue for data, an ordinal blue ramp for tiers).
"""
from html import escape
import json

from evidence import BASELINES, CAPACITIES, summary
from scoring import MAX_POINTS, QUESTIONS, THRESHOLDS, TIERS, public_table

DATA = summary()
TABLE = public_table()


def pct(value, digits=1):
    """0.3512 -> '35,1 %' (Peruvian convention: decimal comma, non-breaking space)."""
    return f"{value * 100:.{digits}f}".replace(".", ",") + " %"


def pct_points(value, digits=1):
    """Value already in percent: 34.9 -> '34,9 %'."""
    return f"{value:.{digits}f}".replace(".", ",") + " %"


def dec(value, digits=3):
    return f"{value:.{digits}f}".replace(".", ",")


def thousands(value):
    return f"{value:,}".replace(",", " ")


def e(text):
    return escape(str(text), quote=True)


# --------------------------------------------------------------------------- charts

def trend_svg(points):
    width, height, left, right, top, bottom = 520, 250, 46, 64, 20, 36
    ymax = 40
    step = (width - left - right) / (len(points) - 1)

    def x(i):
        return left + i * step

    def y(value):
        return top + (1 - value / ymax) * (height - top - bottom)

    parts = [f'<svg class="chart" viewBox="0 0 {width} {height}" role="img" aria-labelledby="trend-title trend-desc">',
             '<desc id="trend-desc">Línea de 2020 a 2025; valores en la tabla bajo el gráfico.</desc>']
    for tick in range(0, ymax + 1, 10):
        cls = "axis" if tick == 0 else "grid"
        parts.append(f'<line class="{cls}" x1="{left}" x2="{width - right}" y1="{y(tick):.1f}" y2="{y(tick):.1f}"/>')
        parts.append(f'<text class="tick" x="{left - 8}" y="{y(tick) + 4:.1f}" text-anchor="end">{tick} %</text>')
    for i, point in enumerate(points):
        parts.append(f'<text class="tick" x="{x(i):.1f}" y="{height - 10}" text-anchor="middle">{point["year"]}</text>')
    path = " ".join(f'{"M" if i == 0 else "L"}{x(i):.1f},{y(p["prevalence"]):.1f}' for i, p in enumerate(points))
    parts.append(f'<path class="line" d="{path}"/>')
    for i, point in enumerate(points):
        tip = (f'{pct_points(point["prevalence"])}|{point["year"]} · método OMS 2024 · '
               f'{thousands(point["n"])} niños medidos · con el método anterior el INEI publicó {pct_points(point["inei_previous_method"])}')
        parts.append(f'<g class="pt" tabindex="0" data-tip="{e(tip)}"><circle class="hit" cx="{x(i):.1f}" cy="{y(point["prevalence"]):.1f}" r="12"/>'
                     f'<circle class="dot" cx="{x(i):.1f}" cy="{y(point["prevalence"]):.1f}" r="4"/></g>')
    first, last = points[0], points[-1]
    parts.append(f'<text class="value-label" x="{x(0):.1f}" y="{y(first["prevalence"]) - 14:.1f}" text-anchor="middle">{pct_points(first["prevalence"])}</text>')
    parts.append(f'<text class="value-label strong" x="{x(len(points) - 1) + 12:.1f}" y="{y(last["prevalence"]) + 4:.1f}">{pct_points(last["prevalence"])}</text>')
    parts.append("</svg>")
    return "".join(parts)


def trend_table(points):
    rows = "".join(f'<tr><th scope="row">{p["year"]}</th><td>{pct_points(p["prevalence"])}</td>'
                   f'<td>{pct_points(p["inei_previous_method"])}</td><td>{thousands(p["n"])}</td></tr>' for p in points)
    return ('<table class="data"><thead><tr><th scope="col">Año</th><th scope="col">Método OMS 2024 (HemoAndes)</th>'
            '<th scope="col">Método anterior (INEI)</th><th scope="col">Niños medidos</th></tr></thead>'
            f'<tbody>{rows}</tbody></table>')


def capture_rows(capture, selected="30"):
    rows = []
    for key, name in BASELINES.items():
        values = capture[key]
        cls = "bar-row is-model" if key == "points_table" else "bar-row"
        rows.append(f'<div class="{cls}" tabindex="0" data-key="{e(key)}" data-values="{e(json.dumps(values))}" data-tip="">'
                    f'<span class="bar-name">{e(name)}</span>'
                    f'<span class="bar-track"><span class="bar-fill"></span><span class="bar-value">{pct(values[selected])}</span></span></div>')
    return "".join(rows)


def capture_table(capture):
    head = "".join(f'<th scope="col">{c} %</th>' for c in CAPACITIES)
    body = "".join(f'<tr><th scope="row">{e(name)}</th>' + "".join(f"<td>{pct(capture[key][str(c)])}</td>" for c in CAPACITIES) + "</tr>"
                   for key, name in BASELINES.items())
    return (f'<table class="data"><thead><tr><th scope="col">Estrategia · niños buscados primero</th>{head}</tr></thead>'
            f'<tbody>{body}</tbody></table>')


def tier_ranges():
    high, medium = THRESHOLDS["high"], THRESHOLDS["medium"]
    return {"high": f"{high} a {MAX_POINTS} puntos", "medium": f"{medium} a {high - 1} puntos", "routine": f"0 a {medium - 1} puntos"}


def tier_meters(tiers):
    ranges = tier_ranges()
    rows = []
    for key in ("high", "medium", "routine"):
        t = tiers[key]
        tip = (f'{pct(t["prevalence"])} con anemia|{TIERS[key]["label"]} ({ranges[key]}): {pct(t["share_of_children"], 0)} de los niños, '
               f'{pct(t["share_of_anaemia_cases"], 0)} de todos los casos')
        rows.append(f'<div class="meter-row tier-{key}" tabindex="0" data-tip="{e(tip)}">'
                    f'<span class="meter-name">{e(TIERS[key]["label"])}<small>{e(ranges[key])} · {pct(t["share_of_children"], 0)} de los niños</small></span>'
                    f'<span class="meter-track"><span class="meter-fill"></span></span>'
                    f'<span class="meter-value">{pct(t["prevalence"], 0)}</span></div>')
    return "".join(rows)


def tier_table(tiers):
    ranges = tier_ranges()
    body = "".join(f'<tr><th scope="row">{e(TIERS[k]["label"])}</th><td>{e(ranges[k])}</td><td>{pct(tiers[k]["share_of_children"])}</td>'
                   f'<td>{pct(tiers[k]["prevalence"])}</td><td>{pct(tiers[k]["share_of_anaemia_cases"])}</td><td>{thousands(tiers[k]["n"])}</td></tr>'
                   for k in ("high", "medium", "routine"))
    return ('<table class="data"><thead><tr><th scope="col">Nivel</th><th scope="col">Puntos</th><th scope="col">Niños</th>'
            '<th scope="col">Con anemia</th><th scope="col">Parte de los casos</th><th scope="col">n</th></tr></thead>'
            f'<tbody>{body}</tbody></table>')


SUBGROUP_NAMES = {
    "year 2024": "Año 2024", "year 2025": "Año 2025", "urban": "Urbano", "rural": "Rural",
    "region Lima Metropolitana": "Lima Metropolitana", "region Resto Costa": "Resto de la costa",
    "region Sierra": "Sierra", "region Selva": "Selva", "Arequipa": "Arequipa", "Puno": "Puno",
    "age 6-11": "6 a 11 meses", "age 12-17": "12 a 17 meses", "age 18-23": "18 a 23 meses", "age 24-35": "24 a 35 meses",
}


def subgroup_table(subgroups):
    rows = []
    for key, name in SUBGROUP_NAMES.items():
        values = subgroups.get(key)
        if not values or values.get("suppressed"):
            continue
        rows.append(f'<tr><th scope="row">{e(name)}</th><td>{thousands(values["n"])}</td><td>{pct(values["prevalence"])}</td>'
                    f'<td>{dec(values["auc"])}</td><td>{pct(values["recall_at_30"])}</td></tr>')
    return ('<table class="data"><thead><tr><th scope="col">Grupo (2024–2025)</th><th scope="col">n</th><th scope="col">Con anemia</th>'
            '<th scope="col">AUC</th><th scope="col">Casos hallados buscando al 30 %</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table>')


def reproduction_table(rows):
    body = "".join(f'<tr><th scope="row">{r["year"]} · {e(r["area"])}</th><td>{pct_points(r["published"])}</td><td>{pct_points(r["ours"])}</td></tr>'
                   for r in rows)
    return ('<table class="data"><thead><tr><th scope="col">Año y ámbito</th><th scope="col">Publicado por el INEI</th>'
            f'<th scope="col">Recalculado por HemoAndes</th></tr></thead><tbody>{body}</tbody></table>')


# --------------------------------------------------------------------------- calculator and printable table

def calculator():
    fields = []
    for key, question, options in QUESTIONS:
        opts = "".join(f'<label class="opt"><input type="radio" name="{e(key)}" value="{e(value)}"><span>{e(label)}</span></label>'
                       for value, label in options)
        fields.append(f'<fieldset class="q" data-q="{e(key)}"><legend>{e(question)}</legend><div class="opts">{opts}</div></fieldset>')
    return "".join(fields)


def printable_table():
    rows = []
    for question in TABLE["questions"]:
        choices = "".join(f'<span class="choice">{e(answer["label"])} <b>{answer["points"]}</b></span>' for answer in question["answers"])
        rows.append(f'<tr><th scope="row">{e(question["question"])}</th><td><span class="choices">{choices}</span></td></tr>')
    ranges = tier_ranges()
    foot = " · ".join(f'{e(TIERS[k]["label"])}: {e(ranges[k])}' for k in ("high", "medium", "routine"))
    return ('<table class="data points"><thead><tr><th scope="col">Pregunta</th><th scope="col">Respuestas y puntos</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody>'
            f'<tfoot><tr><td colspan="2">Suma los puntos de las 9 respuestas (máximo {MAX_POINTS}). {foot}.</td></tr></tfoot></table>')


# --------------------------------------------------------------------------- page

def build_html():
    d = DATA
    trend = d["trend"]
    latest = trend[-1]
    published = {(r["year"], r["area"]): r for r in d["reproduction"]}
    peru, arequipa, puno = (published[(latest["year"], area)] for area in ("Perú", "Arequipa", "Puno"))
    capture = d["capture"]
    tiers = d["tiers"]
    model30, random30 = capture["points_table"]["30"], capture["baseline_random"]["30"]
    youngest30, department30 = capture["baseline_younger_first"]["30"], capture["baseline_department"]["30"]
    puno_auc = d["subgroups"].get("Puno", {}).get("auc")
    calibration = d["calibration"]
    sources = d["sources"]
    n_total = d["n_train"] + d["n_test"]
    years_train = f'{d["train_years"][0]}–{d["train_years"][-1]}'
    years_test = f'{d["test_years"][0]}–{d["test_years"][-1]}'

    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>HemoAndes · Priorizar la búsqueda de anemia infantil con datos ENDES</title>
<meta name="description" content="Tabla de 9 preguntas, construida y validada con microdatos ENDES del INEI, para decidir a quién buscar primero en la lucha contra la anemia infantil.">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<a class="skip" href="#herramienta">Ir a la herramienta</a>
<header class="top">
  <div class="wrap top-inner">
    <a class="brand" href="#inicio"><img src="/favicon.svg" alt="" width="28" height="28"><span>HemoAndes</span></a>
    <nav aria-label="Secciones">
      <a href="#problema">Problema</a><a href="#herramienta">Herramienta</a><a href="#evidencia">Evidencia</a><a href="#limites">Límites</a><a href="#metodo">Método</a>
    </nav>
  </div>
</header>
<main id="inicio">
<section class="hero">
  <div class="wrap">
    <p class="kicker">Anemia infantil · Perú · datos ENDES {e(trend[0]["year"])}–{e(latest["year"])}</p>
    <h1>Encontrar antes a los niños con anemia cuando no alcanza para visitar a todos</h1>
    <p class="lead">Una tabla de 9 preguntas, construida con {thousands(n_total)} niñas y niños de la Encuesta Demográfica y de Salud Familiar (INEI), que ordena la búsqueda activa y el seguimiento. No reemplaza el dosaje de hemoglobina: decide a quién buscar primero.</p>
    <div class="kpis" role="list">
      <div class="kpi" role="listitem"><p class="kpi-label">Perú, {latest["year"]}</p><p class="kpi-value">{pct_points(peru["published"])}</p><p class="kpi-note">niñas y niños de 6 a 35 meses con anemia</p></div>
      <div class="kpi" role="listitem"><p class="kpi-label">Arequipa, {latest["year"]}</p><p class="kpi-value">{pct_points(arequipa["published"])}</p><p class="kpi-note">por encima del promedio nacional</p></div>
      <div class="kpi" role="listitem"><p class="kpi-label">Puno, {latest["year"]}</p><p class="kpi-value">{pct_points(puno["published"])}</p><p class="kpi-note">más de la mitad</p></div>
    </div>
    <p class="fine">Método OMS 2024 adoptado por el MINSA (RM 251-2024-MINSA). Recalculamos cada cifra desde los microdatos públicos y coincide con la publicada por el <a href="{e(sources["inei_report"])}" rel="noopener">INEI</a>.</p>
    <p class="cta"><a class="btn" href="#herramienta">Probar la herramienta</a><a class="btn ghost" href="#evidencia">Ver la evidencia</a></p>
  </div>
</section>

<section id="problema" class="band">
  <div class="wrap two">
    <div>
      <h2>Un problema que no baja</h2>
      <p>Con el método vigente, la anemia en niñas y niños de 6 a 35 meses pasó de {pct_points(trend[0]["prevalence"])} en {trend[0]["year"]} a {pct_points(latest["prevalence"])} en {latest["year"]}. Uno de cada tres niños la tiene, justo en la edad en que el hierro es decisivo para el desarrollo.</p>
      <p>Los equipos de salud deben tamizar y hacer seguimiento a cada niño, pero el personal para visitas domiciliarias y llamadas es limitado. Cuando no se llega a todos a tiempo, el orden importa: a quién buscar primero.</p>
      <p class="fine">El INEI publica {trend[0]["year"]}–{trend[-3]["year"]} con el método anterior (cifras más altas, no comparables). HemoAndes recalculó toda la serie con el método OMS 2024 para que sea comparable. {trend[0]["year"]} y {trend[1]["year"]}: trabajo de campo afectado por la pandemia.</p>
    </div>
    <figure class="card">
      <figcaption><span id="trend-title" class="fig-title">Anemia en niñas y niños de 6 a 35 meses, Perú</span><span class="fig-sub">Método OMS 2024, misma definición todos los años</span></figcaption>
      {trend_svg(trend)}
      <details><summary>Ver como tabla</summary>{trend_table(trend)}</details>
    </figure>
  </div>
</section>

<section id="herramienta">
  <div class="wrap">
    <h2>La herramienta: 9 preguntas, de 0 a {MAX_POINTS} puntos</h2>
    <p class="section-lead">Las respuestas se conocen sin análisis de sangre: están en el registro del establecimiento o se observan en un control CRED o una visita. No pide nombres ni documentos y no guarda nada.</p>
    <div class="tool">
      <form id="calc" class="calc" autocomplete="off">
        {calculator()}
        <div class="calc-actions"><button type="reset" class="btn ghost">Borrar respuestas</button></div>
      </form>
      <aside class="result card" aria-live="polite" data-overall="{d["prevalence_test"]}" data-total="{len(QUESTIONS)}">
        <p class="result-kicker">Resultado</p>
        <div id="result-empty"><p class="result-empty">Responde las {len(QUESTIONS)} preguntas para ver el puntaje.</p><p class="progress"><span id="progress">0 de {len(QUESTIONS)}</span> respondidas</p></div>
        <div id="result-body" hidden>
          <p class="hero-figure"><span id="r-points">0</span><span class="hero-max"> / {MAX_POINTS} puntos</span></p>
          <p class="tier-badge" id="r-tier">—</p>
          <p class="result-observed" id="r-observed"></p>
          <p class="result-action" id="r-action"></p>
          <details><summary>Ver el detalle de los puntos</summary><ul class="breakdown" id="r-breakdown"></ul></details>
        </div>
        <p class="reminder" id="r-error" hidden></p>
        <p class="reminder">Todas las niñas y los niños deben tener su tamizaje de hemoglobina según la norma vigente. La tabla solo ordena a quién buscar primero; no diagnostica ni reemplaza el criterio del personal de salud.</p>
      </aside>
    </div>
    <section id="tabla" class="printable">
      <div class="printable-head">
        <h3>Tabla de puntos para usar en papel</h3>
        <button type="button" class="btn ghost" id="print-table">Imprimir la tabla</button>
      </div>
      <p class="fine">Para puestos de salud sin internet. Misma tabla que la calculadora ({e(TABLE["version"])}); entrenada con ENDES {years_train}, validada con ENDES {years_test}.</p>
      {printable_table()}
    </section>
  </div>
</section>

<section id="evidencia" class="band">
  <div class="wrap">
    <h2>¿Cuánto ayuda? Evidencia honesta</h2>
    <p class="section-lead">Construimos la tabla con ENDES {years_train} ({thousands(d["n_train"])} niños) y la evaluamos una sola vez con ENDES {years_test} ({thousands(d["n_test"])} niños), datos que no se usaron para construirla. Todos los resultados usan los factores de expansión de la encuesta.</p>
    <div class="evidence-grid">
      <figure class="card">
        <figcaption><span class="fig-title">Casos de anemia encontrados según a quién se busca primero</span><span class="fig-sub">ENDES {years_test}. Porcentaje de todos los niños con anemia que estarían en el grupo buscado primero.</span></figcaption>
        <fieldset class="segmented"><legend>Si el equipo alcanza a buscar primero al…</legend>
          {"".join(f'<label><input type="radio" name="capacity" value="{c}"{" checked" if c == 30 else ""}><span>{c} % de los niños</span></label>' for c in CAPACITIES)}
        </fieldset>
        <div class="bars" id="capture">{capture_rows(capture)}</div>
        <details><summary>Ver como tabla</summary>{capture_table(capture)}</details>
      </figure>
      <div class="stats">
        <div class="stat card"><p class="kpi-label">Buscando primero al 30 % de los niños</p><p class="kpi-value">{pct(model30)}</p><p class="kpi-note">de los casos de anemia, frente a {pct(random30)} al azar, {pct(youngest30)} empezando por los más pequeños y {pct(department30)} según la anemia del departamento.</p></div>
        <div class="stat card"><p class="kpi-label">Capacidad para ordenar (AUC)</p><p class="kpi-value">{dec(d["auc"])}</p><p class="kpi-note">IC 95 %: {dec(d["auc_ci95"][0])}–{dec(d["auc_ci95"][1])}. Dentro de cada departamento: {dec(d["auc_within_department"])}. Para anemia moderada o severa: {dec(d["auc_moderate_or_severe"], 2)}.</p></div>
      </div>
    </div>
    <figure class="card tiers">
      <figcaption><span class="fig-title">Niños con anemia en cada nivel de prioridad</span><span class="fig-sub">ENDES {years_test}. Promedio de todos los niños: {pct(d["prevalence_test"])}.</span></figcaption>
      <div class="meters">{tier_meters(tiers)}</div>
      <details><summary>Ver como tabla</summary>{tier_table(tiers)}</details>
    </figure>
    <details class="card more"><summary>Resultados por grupo</summary>{subgroup_table(d["subgroups"])}<p class="fine">Se omiten grupos con menos de 100 niños o menos de 20 casos.</p></details>
  </div>
</section>

<section id="limites">
  <div class="wrap">
    <h2>Lo que la tabla no hace</h2>
    <ul class="limits">
      <li><strong>No decide a quién no tamizar.</strong> Ordena de forma moderada (AUC {dec(d["auc"])}): una parte de los niños con anemia queda en prioridad habitual. El tamizaje universal sigue siendo necesario.</li>
      <li><strong>Casi no distingue donde la anemia es muy alta.</strong> En Puno el AUC es {dec(puno_auc) if puno_auc else "bajo"}: allí conviene buscar a todos, no priorizar.</li>
      <li><strong>Muestra lo observado, no una probabilidad.</strong> La anemia subió entre {years_train} y {years_test}; una probabilidad del modelo quedaría {dec(abs(calibration["observed"] - calibration["predicted"]) * 100, 1)} puntos por debajo de lo real. Por eso informamos cuántos niños de cada nivel tenían anemia en {years_test}.</li>
      <li><strong>El límite está en los datos, no en el algoritmo.</strong> Un modelo de gradient boosting con más variables llega a AUC {dec(d["auc_gradient_boosting"])}, casi lo mismo que la tabla de 9 preguntas.</li>
      <li><strong>Validada en una encuesta de hogares, no en establecimientos.</strong> Falta probarla con registros reales de CRED antes de usarla en servicio. No es un dispositivo médico.</li>
    </ul>
  </div>
</section>

<section id="metodo" class="band">
  <div class="wrap two">
    <div>
      <h2>Método reproducible</h2>
      <ol class="steps">
        <li><strong>Datos públicos.</strong> Microdatos ENDES {trend[0]["year"]}–{latest["year"]} del <a href="{e(sources["microdata"])}" rel="noopener">portal del INEI</a>, con huella SHA-256 de cada archivo descargado.</li>
        <li><strong>Población.</strong> Niñas y niños de 6 a 35 meses que durmieron en el hogar la noche anterior, con hemoglobina medida; resultados ponderados por el factor de expansión.</li>
        <li><strong>Etiqueta.</strong> Ajuste por altitud desde 500 m y puntos de corte de 10,5 g/dL (6–23 meses) y 11,0 g/dL (24–59 meses), como el INEI: coincide con su variable oficial en el 100 % de los niños de {years_test}.</li>
        <li><strong>Modelo.</strong> Regresión logística ponderada convertida en puntos enteros, comparada con gradient boosting y con reglas simples.</li>
        <li><strong>Validación.</strong> Temporal (entrenar con {years_train}, evaluar con {years_test}) e intervalos por bootstrap de conglomerados.</li>
      </ol>
      <p><a href="{e(sources["repository"])}" rel="noopener">Código, datos agregados y ficha del modelo en GitHub</a> · <a href="/docs">API</a></p>
    </div>
    <div>
      <h3>Cifras oficiales reproducidas</h3>
      {reproduction_table(d["reproduction"])}
      <h3>Privacidad</h3>
      <p>Los microdatos se procesan en local y nunca se publican. Esta web solo contiene la tabla de puntos y resultados agregados. La calculadora no pide datos que identifiquen a una persona y no guarda ni registra respuestas.</p>
      <h3>Siguiente paso</h3>
      <p>Propuesta de piloto retrospectivo con una red de salud, con datos anonimizados y aprobación ética: comprobar si el historial de hemoglobina y suplementación de cada niño mejora la priorización frente a esta línea base.</p>
    </div>
  </div>
</section>
</main>
<footer class="foot">
  <div class="wrap">
    <p><strong>HemoAndes</strong> · Prototipo de investigación para HSIL Hackathon 2027. Datos: INEI, ENDES {trend[0]["year"]}–{latest["year"]} (microdatos públicos).</p>
    <p>No es un dispositivo médico. No reemplaza el dosaje de hemoglobina ni el criterio del personal de salud.</p>
  </div>
</footer>
<script src="/assets/site.js"></script>
</body>
</html>
"""


def build_css():
    tiers = DATA["tiers"]
    initial = DATA["capture"]
    widths = "\n".join(f'#capture .bar-row[data-key="{key}"] .bar-fill{{width:{initial[key]["30"] * 100:.2f}%}}' for key in BASELINES)
    meters = "\n".join(f".tier-{key} .meter-fill{{width:{tiers[key]['prevalence'] * 100:.2f}%}}" for key in ("high", "medium", "routine"))
    return CSS_BASE + "\n/* data-driven widths (generated) */\n" + widths + "\n" + meters + "\n"


CSS_BASE = r"""
:root{color-scheme:light;
  --page:#f9f9f9;--surface:#ffffff;--ink:#191919;--ink-2:#666666;--grid:#e7e7e7;--axis:#c2c2c2;
  --border:rgba(11,11,11,.10);--series:#257de0;--muted-mark:#b3b3b3;--link:#1b64be;--btn:#1b64be;--btn-ink:#ffffff;
  --tier-routine:#84b9f3;--tier-medium:#257de0;--tier-high:#0f4a96;--track:#cce3fd;--band:#f1f5fa;--brand:#991b1b;
  --shadow:0 1px 2px rgba(0,0,0,.06),0 4px 16px rgba(0,0,0,.05)}
@media (prefers-color-scheme:dark){:root{color-scheme:dark;
  --page:#0b0b0b;--surface:#191919;--ink:#efefef;--ink-2:#9c9c9c;--grid:#303030;--axis:#474747;
  --border:rgba(255,255,255,.10);--series:#338ced;--muted-mark:#5c5c5c;--link:#84b9f3;--btn:#338ced;--btn-ink:#0b0b0b;
  --tier-routine:#1757ac;--tier-medium:#338ced;--tier-high:#9dc8f7;--track:#1d2733;--band:#111418;--brand:#f87171;
  --shadow:none}}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
body{margin:0;background:var(--page);color:var(--ink);font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:var(--link)}
a:focus-visible,button:focus-visible,input:focus-visible+span,[tabindex]:focus-visible,summary:focus-visible{outline:2px solid var(--series);outline-offset:2px}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px}
.skip{position:absolute;left:-999px}.skip:focus{left:12px;top:12px;z-index:10;background:var(--surface);padding:8px 12px}
.top{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--page) 88%,transparent);backdrop-filter:blur(8px);border-bottom:1px solid var(--border)}
.top-inner{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:56px}
.brand{display:flex;align-items:center;gap:10px;color:var(--ink);text-decoration:none;font-weight:700;letter-spacing:.01em}
nav{display:flex;gap:4px;flex-wrap:wrap}
nav a{color:var(--ink-2);text-decoration:none;padding:6px 10px;border-radius:8px;font-size:.95rem}
nav a:hover{color:var(--ink);background:var(--band)}
.hero{padding:64px 0 48px}
.kicker{color:var(--ink-2);font-size:.9rem;text-transform:uppercase;letter-spacing:.08em;margin:0 0 12px}
h1{font-size:clamp(2rem,4.4vw,3.1rem);line-height:1.12;margin:0 0 18px;max-width:22ch;letter-spacing:-.01em}
h2{font-size:clamp(1.5rem,2.6vw,2rem);line-height:1.2;margin:0 0 14px}
h3{font-size:1.1rem;margin:24px 0 10px}
.lead{font-size:1.2rem;color:var(--ink-2);max-width:64ch;margin:0 0 28px}
.section-lead{color:var(--ink-2);max-width:72ch;margin:0 0 24px}
.fine{color:var(--ink-2);font-size:.88rem}
section{padding:56px 0}
.band{background:var(--band);border-top:1px solid var(--border);border-bottom:1px solid var(--border)}
.two{display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:start}
.card{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:20px;box-shadow:var(--shadow);margin:0}
.kpis{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;max-width:860px}
.kpi,.stat{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:18px 20px}
.kpi-label{margin:0;color:var(--ink-2);font-size:.9rem}
.kpi-value{margin:4px 0 2px;font-size:2.2rem;font-weight:650;line-height:1.1}
.kpi-note{margin:0;color:var(--ink-2);font-size:.9rem}
.cta{display:flex;gap:12px;flex-wrap:wrap;margin-top:24px}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:0 18px;border-radius:10px;border:1px solid var(--btn);background:var(--btn);color:var(--btn-ink);font:inherit;font-weight:600;text-decoration:none;cursor:pointer}
.btn.ghost{background:transparent;color:var(--link);border-color:var(--border)}
.btn.ghost:hover{border-color:var(--link)}
figure{margin:0}
figcaption{display:flex;flex-direction:column;gap:2px;margin-bottom:12px}
.fig-title{font-weight:650}
.fig-sub{color:var(--ink-2);font-size:.88rem}
.chart{width:100%;height:auto;display:block;overflow:visible}
.chart .grid{stroke:var(--grid);stroke-width:1}
.chart .axis{stroke:var(--axis);stroke-width:1}
.chart .tick{fill:var(--ink-2);font-size:13px;font-variant-numeric:tabular-nums}
.chart .line{fill:none;stroke:var(--series);stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.chart .dot{fill:var(--series);stroke:var(--surface);stroke-width:2}
.chart .hit{fill:transparent}
.chart .pt{cursor:default;outline:none}
.chart .pt:hover .dot,.chart .pt:focus .dot{r:6}
.chart .value-label{fill:var(--ink-2);font-size:14px}
.chart .value-label.strong{fill:var(--ink);font-weight:650}
details{margin-top:12px}
summary{cursor:pointer;color:var(--link);font-size:.92rem}
table.data{width:100%;border-collapse:collapse;margin-top:10px;font-size:.92rem}
table.data th,table.data td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--grid);vertical-align:top}
table.data td,table.data .num{font-variant-numeric:tabular-nums}
table.data thead th{color:var(--ink-2);font-weight:600;border-bottom:1px solid var(--axis)}
table.data tfoot td{color:var(--ink-2);border-bottom:0}
.num{text-align:right!important}
.tool{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:28px;align-items:start}
.calc{display:grid;gap:14px}
.q{border:1px solid var(--border);border-radius:12px;padding:12px 14px 14px;margin:0;background:var(--surface)}
.q legend{padding:0 4px;font-weight:600}
.opts{display:flex;flex-wrap:wrap;gap:8px;margin-top:6px}
.opt{position:relative}
.opt input{position:absolute;opacity:0;width:1px;height:1px}
.opt span{display:inline-flex;align-items:center;min-height:40px;padding:0 14px;border:1px solid var(--border);border-radius:999px;cursor:pointer;background:var(--page);font-size:.95rem}
.opt input:checked+span{background:var(--btn);border-color:var(--btn);color:var(--btn-ink);font-weight:600}
.opt span:hover{border-color:var(--link)}
.calc-actions{display:flex;justify-content:flex-end}
.result{position:sticky;top:76px}
.result-kicker{margin:0;color:var(--ink-2);font-size:.85rem;text-transform:uppercase;letter-spacing:.08em}
.result-empty{font-size:1.05rem;margin:10px 0 4px}
.progress{color:var(--ink-2);margin:0}
.hero-figure{margin:6px 0 0;font-size:3.5rem;font-weight:700;line-height:1.05}
.hero-max{font-size:1.1rem;font-weight:500;color:var(--ink-2)}
.tier-badge{display:inline-flex;align-items:center;gap:8px;margin:10px 0 6px;font-weight:650;font-size:1.1rem}
.tier-badge::before{content:"";width:14px;height:14px;border-radius:4px;background:var(--muted-mark)}
.tier-badge.tier-high::before{background:var(--tier-high)}
.tier-badge.tier-medium::before{background:var(--tier-medium)}
.tier-badge.tier-routine::before{background:var(--tier-routine)}
.result-observed{margin:6px 0}
.result-action{margin:6px 0;font-weight:600}
.breakdown{list-style:none;padding:0;margin:8px 0 0;font-size:.92rem}
.breakdown li{display:flex;justify-content:space-between;gap:12px;padding:5px 0;border-bottom:1px solid var(--grid)}
.breakdown li span:last-child{font-variant-numeric:tabular-nums;color:var(--ink-2);white-space:nowrap}
.reminder{color:var(--ink-2);font-size:.88rem;border-top:1px solid var(--grid);padding-top:10px;margin:14px 0 0}
.printable{padding:40px 0 0}
.printable-head{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap}
.printable-head h3{margin:0}
table.points th[scope=row]{width:34%;font-weight:600}
.choices{display:flex;flex-wrap:wrap;gap:6px 18px}
.choice{white-space:nowrap}
.choice b{display:inline-block;min-width:1.6em;margin-left:4px;padding:0 6px;border-radius:6px;background:var(--band);text-align:center;font-variant-numeric:tabular-nums}
.evidence-grid{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:20px;align-items:start;margin-bottom:20px}
.stats{display:grid;gap:16px}
.segmented{display:flex;flex-wrap:wrap;gap:6px;border:0;padding:0;margin:0 0 14px}
.segmented legend{width:100%;padding:0;margin-bottom:6px;color:var(--ink-2);font-size:.92rem}
.segmented label{position:relative}
.segmented input{position:absolute;opacity:0;width:1px;height:1px}
.segmented span{display:inline-flex;align-items:center;min-height:36px;padding:0 12px;border:1px solid var(--border);border-radius:8px;cursor:pointer;font-size:.9rem;background:var(--page)}
.segmented input:checked+span{border-color:var(--series);box-shadow:inset 0 0 0 1px var(--series);font-weight:650}
.bars{display:grid;gap:12px}
.bar-row{display:grid;grid-template-columns:minmax(0,13rem) minmax(0,1fr);align-items:center;gap:12px;outline:none;border-radius:8px;padding:2px 4px}
.meter-row{display:grid;grid-template-columns:minmax(0,13rem) minmax(0,1fr) 3.4rem;align-items:center;gap:12px;outline:none;border-radius:8px;padding:2px 4px}
.bar-row:hover,.bar-row:focus-visible,.meter-row:hover,.meter-row:focus-visible{background:var(--band)}
.bar-name,.meter-name{font-size:.95rem}
.meter-name small{display:block;color:var(--ink-2);font-size:.82rem}
.bar-track{display:flex;align-items:center;gap:8px;min-height:28px;border-left:1px solid var(--axis)}
.meter-track{height:20px;display:block;position:relative}
.bar-fill{display:block;flex:none;height:20px;border-radius:0 4px 4px 0;background:var(--muted-mark);transition:width .35s ease}
.is-model .bar-fill{background:var(--series)}
.is-model .bar-name{font-weight:650}
.bar-value{font-weight:600;white-space:nowrap}
.meter-value{font-variant-numeric:tabular-nums;text-align:right;font-weight:600}
@media (prefers-reduced-motion:reduce){.bar-fill{transition:none}}
.meter-track{background:var(--track);border-radius:4px}
.meter-fill{display:block;height:20px;border-radius:4px}
.tier-high .meter-fill{background:var(--tier-high)}
.tier-medium .meter-fill{background:var(--tier-medium)}
.tier-routine .meter-fill{background:var(--tier-routine)}
.meters{display:grid;gap:14px}
.tiers{margin-bottom:20px}
.more summary{font-weight:600}
.limits{display:grid;gap:12px;padding:0;list-style:none;max-width:80ch}
.limits li{background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:14px 16px}
.steps{padding-left:1.2rem;display:grid;gap:8px}
.foot{padding:32px 0 48px;color:var(--ink-2);font-size:.9rem;border-top:1px solid var(--border)}
.tooltip{position:fixed;z-index:20;max-width:300px;background:var(--surface);color:var(--ink);border:1px solid var(--border);border-radius:10px;padding:8px 10px;box-shadow:0 6px 24px rgba(0,0,0,.14);pointer-events:none;font-size:.85rem;line-height:1.4}
.tooltip strong{display:block;font-size:1rem}
.tooltip span{color:var(--ink-2)}
@media (max-width:900px){.two,.tool,.evidence-grid{grid-template-columns:1fr}.result{position:static}}
@media (max-width:640px){.kpis{grid-template-columns:1fr}.bar-row{grid-template-columns:1fr}.meter-row{grid-template-columns:1fr 3.4rem}.meter-name{grid-column:1/-1}nav{display:none}.hero{padding-top:40px}}
@media print{
  .top,.cta,.skip,.calc,.result,#print-table,.segmented,summary,.foot{display:none!important}
  body{background:#fff;color:#000}.band{background:#fff}
  body.print-only-table main>*{display:none}
  body.print-only-table #herramienta{display:block;padding:0}
  body.print-only-table #herramienta>.wrap>*:not(#tabla){display:none}
  details{display:block}details>*{display:block}
}
"""

JS = r"""(() => {
  "use strict";
  const tip = document.createElement("div");
  tip.className = "tooltip";
  tip.hidden = true;
  document.body.appendChild(tip);

  function showTip(el, x, y) {
    const text = el.getAttribute("data-tip");
    if (!text) return;
    const parts = text.split("|");
    tip.textContent = "";
    const lead = document.createElement("strong");
    lead.textContent = parts[0];
    tip.appendChild(lead);
    if (parts.length > 1) {
      const rest = document.createElement("span");
      rest.textContent = parts.slice(1).join(" ");
      tip.appendChild(rest);
    }
    tip.hidden = false;
    const box = tip.getBoundingClientRect();
    let left = x + 14, top = y + 14;
    if (left + box.width > window.innerWidth - 8) left = x - box.width - 14;
    if (top + box.height > window.innerHeight - 8) top = y - box.height - 14;
    tip.style.left = Math.max(8, left) + "px";
    tip.style.top = Math.max(8, top) + "px";
  }
  function hideTip() { tip.hidden = true; }
  function bindTips(root) {
    root.querySelectorAll("[data-tip]").forEach((el) => {
      el.addEventListener("pointermove", (event) => showTip(el, event.clientX, event.clientY));
      el.addEventListener("pointerleave", hideTip);
      el.addEventListener("focus", () => { const b = el.getBoundingClientRect(); showTip(el, b.left + b.width / 2, b.bottom); });
      el.addEventListener("blur", hideTip);
    });
  }

  const percent = (value) => (value * 100).toFixed(1).replace(".", ",") + " %";

  // Capacity selector: same data as the table view, re-drawn for the chosen share of children.
  const rows = document.querySelectorAll("#capture .bar-row");
  function setCapacity(capacity) {
    rows.forEach((row) => {
      const values = JSON.parse(row.getAttribute("data-values"));
      const value = values[capacity];
      row.querySelector(".bar-fill").style.width = (value * 100).toFixed(2) + "%";
      row.querySelector(".bar-value").textContent = percent(value);
      const ratio = (value / (Number(capacity) / 100)).toFixed(1).replace(".", ",");
      const name = row.querySelector(".bar-name").textContent;
      row.setAttribute("data-tip", percent(value) + " de los casos|" + name + ": buscando primero al " + capacity +
        " % de los niños. " + ratio + " veces lo que se encontraría al azar.");
    });
  }
  document.querySelectorAll('input[name="capacity"]').forEach((input) => {
    input.addEventListener("change", () => setCapacity(input.value));
  });
  const selected = document.querySelector('input[name="capacity"]:checked');
  if (selected) setCapacity(selected.value);
  bindTips(document);

  // Calculator: the server computes the points from the published table.
  const form = document.getElementById("calc");
  const card = document.querySelector(".result");
  if (form && card) {
    const total = Number(card.getAttribute("data-total"));
    const overall = Number(card.getAttribute("data-overall"));
    const names = Array.from(form.querySelectorAll("fieldset[data-q]")).map((f) => f.getAttribute("data-q"));
    const empty = document.getElementById("result-empty");
    const body = document.getElementById("result-body");
    const progress = document.getElementById("progress");
    const error = document.getElementById("r-error");
    let request = 0;

    function render(result) {
      document.getElementById("r-points").textContent = String(result.points);
      const badge = document.getElementById("r-tier");
      badge.textContent = result.tier_label;
      badge.className = "tier-badge tier-" + result.tier;
      const per100 = Math.round(result.observed_prevalence * 100);
      const avg100 = Math.round(overall * 100);
      document.getElementById("r-observed").textContent = "En 2024–2025, " + per100 +
        " de cada 100 niñas y niños con este nivel de prioridad tenían anemia (promedio: " + avg100 + " de cada 100).";
      document.getElementById("r-action").textContent = result.action;
      const list = document.getElementById("r-breakdown");
      list.textContent = "";
      result.breakdown.forEach((item) => {
        const li = document.createElement("li");
        const left = document.createElement("span");
        left.textContent = item.question + ": " + item.answer;
        const right = document.createElement("span");
        right.textContent = (item.points === 1 ? "1 punto" : item.points + " puntos");
        li.append(left, right);
        list.appendChild(li);
      });
      empty.hidden = true;
      body.hidden = false;
    }

    async function update() {
      const data = new FormData(form);
      const answers = {};
      names.forEach((name) => { const value = data.get(name); if (value !== null) answers[name] = value; });
      const done = Object.keys(answers).length;
      progress.textContent = done + " de " + total;
      error.hidden = true;
      if (done < total) { body.hidden = true; empty.hidden = false; return; }
      const mine = ++request;
      try {
        const response = await fetch("/api/score", {
          method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(answers),
        });
        if (mine !== request) return;
        if (!response.ok) throw new Error("status " + response.status);
        render(await response.json());
      } catch (problem) {
        if (mine !== request) return;
        error.textContent = "No se pudo calcular el puntaje. Usa la tabla para imprimir que está debajo.";
        error.hidden = false;
      }
    }
    form.addEventListener("change", update);
    form.addEventListener("reset", () => window.setTimeout(update, 0));
    form.addEventListener("submit", (event) => event.preventDefault());
  }

  const printButton = document.getElementById("print-table");
  if (printButton) {
    printButton.addEventListener("click", () => {
      document.body.classList.add("print-only-table");
      window.print();
    });
    window.addEventListener("afterprint", () => document.body.classList.remove("print-only-table"));
  }
})();
"""

ICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128"><rect width="128" height="128" rx="28" fill="#991b1b"/>'
        '<path d="M64 18C48 43 31 58 31 79a33 33 0 0 0 66 0c0-21-17-36-33-61Z" fill="#fff"/>'
        '<path d="m42 79 13-12 10 16 12-20 9 10" stroke="#b91c1c" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>')

HTML = build_html()
CSS = build_css()
