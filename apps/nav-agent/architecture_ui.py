"""Bilingual visual explanation of the implemented architecture, not a live execution trace."""
from html import escape

CSS = """
.arch-shell{background:#072d29;color:#eefbf4;border:1px solid #295c51;border-radius:24px;padding:clamp(20px,4vw,42px);overflow:hidden;min-width:0}
.arch-shell .arch-kicker{color:#a9dac9;font-size:11px;font-weight:800;letter-spacing:.12em}
.arch-shell h3{font-size:clamp(23px,3vw,34px);letter-spacing:-.035em;margin:12px 0}
.arch-intro{color:#c4ded4;max-width:720px;font-size:15px}
.arch-flow{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;margin:28px 0;align-items:start;position:relative}
.arch-flow:before{content:"";position:absolute;left:8%;right:8%;top:25px;height:2px;background:linear-gradient(90deg,#487f70,#b1ebd4,#487f70)}
.arch-node{position:relative;min-width:0;border:1px solid #548778;background:#103f36;border-radius:14px;padding:12px;overflow-wrap:anywhere}
.arch-node summary{cursor:pointer;list-style:none;min-height:85px;display:flex;flex-direction:column;gap:10px}
.arch-node summary::-webkit-details-marker{display:none}
.arch-index{width:28px;height:28px;display:grid;place-items:center;border:1px solid #8dc9b5;border-radius:8px;color:#c8f7e3;font-size:11px;font-weight:800;background:#0c302a}
.arch-node summary strong{font-size:14px;line-height:1.3;color:#f0fbf5}
.arch-node summary small{font-size:11px;color:#b6d9cc}
.arch-node[open]{border-color:#bcf4dc;background:#174b40}
.arch-node p{font-size:13px;color:#e1f3eb;margin:8px 0 0;padding-top:10px;border-top:1px solid #548778}
.arch-branch{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.arch-branch>div{border:1px solid #548778;border-radius:12px;padding:16px;min-width:0;overflow-wrap:anywhere}
.arch-branch b{display:block;color:#d9f9ea;font-size:14px;margin-bottom:5px}
.arch-branch p{font-size:13px;color:#c4ded4;margin:0}
.arch-future{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:18px 0 0}
.arch-future>div{border:1px dashed #8eaaa0;background:#f6faf7;padding:19px;border-radius:13px;min-width:0;overflow-wrap:anywhere}
.arch-future strong{display:block;color:var(--deep);font-size:15px}
.arch-future small{display:block;color:var(--muted);font-size:12px;margin-top:7px}
.arch-note{font-size:13px;color:var(--muted);margin:16px 0 0}
@media(prefers-reduced-motion:no-preference){
 .arch-node{transition:background-color .2s ease,border-color .2s ease}
 .arch-node[open] p{animation:rs-expand .25s ease-out both}
 @supports(animation-timeline:view()){
  .arch-flow:before{transform-origin:left;animation:arch-connect linear both;animation-timeline:view();animation-range:entry 0% entry 100%}
 }
}
@keyframes arch-connect{from{transform:scaleX(.1)}to{transform:scaleX(1)}}
@media(max-width:1000px){.arch-flow{grid-template-columns:minmax(0,1fr);gap:10px}.arch-flow:before{left:26px;right:auto;top:15px;bottom:15px;width:2px;height:auto}.arch-node summary{min-height:44px;display:grid;grid-template-columns:28px minmax(0,1fr);align-items:center;gap:8px}.arch-node summary small{grid-column:2}.arch-future,.arch-branch{grid-template-columns:minmax(0,1fr)}}
@media(max-width:1000px) and (prefers-reduced-motion:no-preference){.arch-flow:before{animation:none}}
@media print{.arch-shell{background:white;color:#142e2d;border:1px solid #548778}.arch-shell h3,.arch-shell .arch-kicker,.arch-intro,.arch-node summary strong,.arch-node summary small,.arch-node p,.arch-branch b,.arch-branch p{color:#142e2d}.arch-node,.arch-node[open]{background:white}.arch-node:not([open])>p{display:block}.arch-flow:before{animation:none}}
"""

def render_architecture(lang):
    en=lang=="en"
    def t(a,b):return a if en else b
    def e(v):return escape(v,quote=True)
    nodes=[
        (t("Preset input","Entrada predefinida"),t("Synthetic IDs only","Solo IDs sintéticos"),t("A preset case and insurer are selected. No free-text clinical entry is offered.","Se selecciona un caso predefinido y un asegurador. No se ofrece texto clínico libre.")),
        (t("Safety gates","Controles de seguridad"),t("Explicit rules","Reglas explícitas"),t("The simulated urgency flag and unvalidated language bypass statistical retrieval. This is not a symptom detector.","La alarma explícita simulada y el idioma no validado omiten la recuperación estadística. No es detección de síntomas.")),
        (t("Local retrieval","Recuperación local"),"TF-IDF · cosine",t("Word and character features match four administrative intents; low similarity or margin leads to abstention.","Las características de palabras y caracteres relacionan cuatro intenciones administrativas; baja similitud o margen conducen a abstención.")),
        (t("Source registry","Catálogo de fuentes"),t("Curated links","Enlaces seleccionados"),t("Versioned official links are associated with the insurer and intent. Team review is pending; no real-time availability check.","Se asocian enlaces oficiales versionados con asegurador e intención. Revisión del equipo pendiente; sin consulta de disponibilidad en vivo.")),
        (t("Guided output","Respuesta guiada"),t("Fixed text or abstention","Texto fijo o abstención"),t("Administrative instructions or a handoff message, not generated clinical advice. No bookings or coverage verification.","Orientación administrativa o mensaje de derivación, no consejo clínico generado. Sin reservas ni verificación de cobertura.")),
    ]
    cards="".join(f'<details class="arch-node" id="arch-node-{i}"><summary><span class="arch-index">{i:02}</span><strong>{e(title)}</strong><small>{e(sub)}</small></summary><p>{e(desc)}</p></details>' for i,(title,sub,desc) in enumerate(nodes,1))
    future=[
        ("ScopeGate v2",t("Offline challenger; independent evaluation pending.","Candidato offline; evaluación independiente pendiente.")),
        ("RAG + LLM",t("Proposed only; controlled evidence retrieval and generation are not yet implemented.","Solo propuesto; recuperación de evidencia y generación controlada aún no implementadas.")),
        ("ClinShield",t("Separate deidentification prototype; not integrated into this flow.","Prototipo separado de desidentificación; no integrado en este flujo.")),
    ]
    future_cards="".join(f'<div><strong>{e(a)}</strong><small>{e(b)}</small></div>' for a,b in future)
    return f"""<section id="architecture" class="chapter"><span class="tag">03 / {t('SYSTEM ARCHITECTURE','ARQUITECTURA DEL SISTEMA')}</span><h2>{t('Intelligence with boundaries.','Inteligencia con límites.')}</h2><p class="chapter-intro">{t('Explore the components of the current research demo. Select each stage to inspect its role.','Explora los componentes de la demo de investigación. Selecciona cada etapa para conocer su función.')}</p><div class="arch-shell"><span class="arch-kicker">{t('IMPLEMENTED · RESEARCH PROTOTYPE','IMPLEMENTADO · PROTOTIPO DE INVESTIGACIÓN')}</span><h3>{t('From preset to official pathway','Del escenario a la ruta oficial')}</h3><p class="arch-intro">{t('Conceptual flow, not a live execution trace. The safety gates may bypass the retrieval stage.','Flujo conceptual, no es una traza de ejecución en vivo. Los controles pueden omitir la recuperación.')}</p><div class="arch-flow">{cards}</div><div class="arch-branch"><div><b>{t('Administrative route','Ruta administrativa')}</b><p>{t('Accepted intent → fixed guidance and source.','Intención aceptada → orientación fija y fuente.')}</p></div><div><b>{t('Human handoff','Derivación humana')}</b><p>{t('Explicit alarm, unvalidated language or abstention → no administrative route.','Alarma explícita, idioma no validado o abstención → sin ruta administrativa.')}</p></div></div></div><h3 style-placeholder="">{t('Research roadmap · not active in demo','Hoja de ruta · no activa en la demo')}</h3><div class="arch-future">{future_cards}</div><p class="arch-note">{t('No patient data, external inference API or clinical diagnosis in the current demo.','Sin datos de pacientes, API externa de inferencia ni diagnóstico clínico en la demo actual.')}</p></section>""".replace(' style-placeholder=""','')
