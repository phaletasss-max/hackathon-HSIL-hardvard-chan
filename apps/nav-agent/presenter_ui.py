"""Presentation controls and proposed multidisciplinary workstreams."""
from html import escape

CSS = """
.team-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:26px 0}
.team-card{border:1px solid var(--line);background:white;border-radius:16px;padding:23px;min-width:0;overflow-wrap:anywhere}
.team-card .team-number{display:block;font-size:12px;font-weight:750;letter-spacing:.12em;color:var(--accent);margin-bottom:18px}
.team-card h3{margin:0 0 9px;font-size:19px}.team-card p{font-size:14px;color:var(--muted);margin:0}
.team-card:last-child{grid-column:span 2;background:var(--mint)}
.pitch-index{display:flex;flex-wrap:wrap;gap:9px;margin:18px 0 0}.pitch-index a{font-size:13px;text-decoration:none;border:1px solid #6d9f91;color:#e2f5ec;border-radius:8px;padding:9px 12px;min-height:44px;display:inline-flex;align-items:center}
.presenter-launch{border:1px solid var(--line);background:white;border-radius:10px;padding:10px 14px;color:var(--deep);font:inherit;font-size:13px;font-weight:700;cursor:pointer;min-height:44px}
.presenter-launch[hidden],.presenter-controls[hidden]{display:none!important}
.presenter-controls{position:fixed;bottom:14px;left:50%;transform:translateX(-50%);z-index:50;display:flex;align-items:center;gap:9px;background:#072d29;color:#e9f9f0;border:1px solid #6da393;border-radius:16px;padding:10px;box-shadow:0 14px 40px #001f2640;width:max-content;max-width:calc(100% - 24px)}
.presenter-controls button{background:#164b40;color:white;border:1px solid #629888;border-radius:8px;font:inherit;font-size:13px;padding:9px 12px;min-height:44px;cursor:pointer}
.presenter-controls button:disabled{opacity:.55;cursor:default}
.presenter-controls button:focus-visible,.presenter-launch:focus-visible{outline:3px solid #d7a45e;outline-offset:3px}
.presenter-status{font-size:12px;min-width:100px;max-width:200px;overflow-wrap:anywhere;padding:0 6px}
body.presenter-active{padding-bottom:100px}
@media(max-width:760px){.team-grid{grid-template-columns:minmax(0,1fr)}.team-card:last-child{grid-column:auto}.presenter-controls{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));width:calc(100% - 24px)}.presenter-status{grid-column:1/-1;max-width:none;text-align:center}.presenter-controls button{padding:8px 5px}body.presenter-active{padding-bottom:145px}}
@media print{.presenter-controls,.presenter-launch,.pitch-index{display:none!important}}
"""
JS = """
(() => {
 const launch=document.getElementById('presenter-launch');
 const controls=document.getElementById('presenter-controls');
 if(!launch||!controls)return;
 const sections=Array.from(document.querySelectorAll('main > section[id]'));
 if(!sections.length)return;
 const previous=document.getElementById('presenter-prev');
 const next=document.getElementById('presenter-next');
 const close=document.getElementById('presenter-close');
 const status=document.getElementById('presenter-status');
 let active=0;
 let pending=false;
 function draw(){
  previous.disabled=active===0;next.disabled=active===sections.length-1;
  const title=sections[active].querySelector('h2');
  status.textContent=(active+1)+' / '+sections.length+' · '+(title?title.textContent:'');
 }
 function move(index){
  active=Math.max(0,Math.min(sections.length-1,index));
  sections[active].scrollIntoView({block:'start',behavior:'instant'});
  draw();
 }
 function sync(){
  pending=false;
  if(controls.hidden)return;
  const header=document.querySelector('header');
  const offset=(getComputedStyle(header).position==='sticky'?header.getBoundingClientRect().height:0)+150;
  let index=0;
  sections.forEach((section,i)=>{if(section.getBoundingClientRect().top<=offset)index=i;});
  if(window.scrollY>=document.documentElement.scrollHeight-innerHeight-2)index=sections.length-1;
  if(index!==active){active=index;draw();}
 }
 launch.hidden=false;
 launch.addEventListener('click',()=>{
  controls.hidden=false;document.body.classList.add('presenter-active');launch.setAttribute('aria-expanded','true');
  move(0);close.focus({preventScroll:true});
 });
 close.addEventListener('click',()=>{
  controls.hidden=true;document.body.classList.remove('presenter-active');launch.setAttribute('aria-expanded','false');launch.focus({preventScroll:true});
 });
 previous.addEventListener('click',()=>move(active-1));
 next.addEventListener('click',()=>move(active+1));
 controls.addEventListener('keydown',event=>{
  if(event.key==='Escape'){event.preventDefault();close.click();}
  else if(event.key==='ArrowLeft'||event.key==='ArrowRight'){event.preventDefault();move(active+(event.key==='ArrowRight'?1:-1));}
 });
 window.addEventListener('scroll',()=>{if(!pending&&!controls.hidden){pending=true;requestAnimationFrame(sync);}},{passive:true});
})();
"""

def render_team(lang):
    en=lang=="en"
    def t(a,b):return a if en else b
    roles=[
        (t("Engineering & AI","Ingeniería e IA"),t("Product, retrieval models, evaluation and reproducible software.","Producto, modelos de recuperación, evaluación y software reproducible.")),
        (t("Cybersecurity","Ciberseguridad"),t("Privacy controls, threat analysis and adversarial testing.","Controles de privacidad, análisis de amenazas y pruebas adversariales.")),
        (t("Business","Negocios"),t("Adoption research, cost modeling and institutional sustainability.","Investigación de adopción, costos y sostenibilidad institucional.")),
        (t("Public policy","Política pública"),t("Official pathways, governance and implementation context.","Rutas oficiales, gobernanza y contexto de implementación.")),
        (t("Nursing & medical studies","Enfermería y estudios de medicina"),t("Workflow review and safety questions, with qualified clinical supervision before any pilot.","Revisión de flujos y preguntas de seguridad, con supervisión clínica habilitada antes de cualquier piloto.")),
    ]
    cards="".join(f'<article class="team-card"><span class="team-number">{i:02}</span><h3>{escape(name)}</h3><p>{escape(desc)}</p></article>' for i,(name,desc) in enumerate(roles,1))
    return f'<section id="team" class="chapter"><span class="tag">06 / {t("THE TEAM","EL EQUIPO")}</span><h2>{t("Built across disciplines.","Construido desde distintas disciplinas.")}</h2><p class="chapter-intro">{t("Proposed workstreams for the multidisciplinary team. Individual assignments and mentors are not confirmed here.","Áreas de trabajo propuestas para el equipo multidisciplinario. Aquí no se confirman asignaciones individuales ni mentores.")}</p><div class="team-grid">{cards}</div></section>'

def controls(lang):
    en=lang=="en"
    def t(a,b):return a if en else b
    launch=f'<button class="presenter-launch" id="presenter-launch" type="button" hidden aria-controls="presenter-controls" aria-expanded="false">{t("Presenter mode","Modo exposición")}</button>'
    toolbar=f'<div id="presenter-controls" class="presenter-controls" role="group" aria-label="{t("Presentation controls","Controles de exposición")}" hidden><div class="presenter-status" id="presenter-status" role="status"></div><button type="button" id="presenter-prev">{t("Previous","Anterior")}</button><button type="button" id="presenter-next">{t("Next","Siguiente")}</button><button type="button" id="presenter-close">{t("Exit","Salir")}</button></div>'
    return launch,toolbar
