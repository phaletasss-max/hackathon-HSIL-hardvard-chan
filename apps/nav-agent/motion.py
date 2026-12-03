"""Progressive, local-only motion shared by the website and presentation."""
CSS = """
/* Content is always visible, even if animation support or JavaScript is absent. */
.motion-progress{position:fixed;top:0;left:0;width:100%;height:3px;z-index:40;border:0;appearance:none;background:transparent;pointer-events:none;display:block}
.motion-progress::-webkit-progress-bar{background:transparent}
.motion-progress::-webkit-progress-value{background:#0b7968}
.motion-progress::-moz-progress-bar{background:#0b7968}
header nav a[href^="#"]{position:relative;transition:color .18s ease,background-color .18s ease}
header nav a[href^="#"][aria-current="location"]{color:var(--deep);box-shadow:inset 0 -2px 0 #0b7968}
header nav a[href^="#"]:hover{color:#0b7968}
main section[id]{scroll-margin-top:120px}
.motion-progress[hidden]{display:none}
@media(min-width:1001px){header{position:sticky;top:0;z-index:30;background:var(--paper);box-shadow:0 5px 22px #12382b08}}
@media(max-width:1000px){main section[id]{scroll-margin-top:18px}}
@media(prefers-reduced-motion:no-preference){
 .hero-copy,.hero>div:first-child{animation:rs-enter .65s cubic-bezier(.2,.7,.2,1) both}
 .hero-art,.art-hero{animation:rs-enter .85s cubic-bezier(.2,.7,.2,1) both}
 .case[open] .case-body{animation:rs-expand .24s ease-out both}
 .case-toggle,.primary,.button,.secondary{transition:transform .18s ease,background-color .18s ease,box-shadow .18s ease}
 @media(hover:hover) and (pointer:fine){.button:hover,.primary:not(:disabled):hover{transform:translateY(-2px);box-shadow:0 8px 22px #12382b24}}
 @supports(animation-timeline:view()){
  .chapter>h2,.chapter>div,.chapter>.chapter-intro,.next-panel>h2,.section>h2,.section>.demo-grid,.section>.panel,.section>.impact-grid,.section>.metrics,.concept-section,.signal-strip,.kpis,.strip{animation:rs-reveal linear both;animation-timeline:view();animation-range:entry 0% entry 100%}
  .chart-line svg rect:last-child{transform-origin:left center;transform-box:fill-box;animation:rs-bar linear both;animation-timeline:view();animation-range:entry 0% entry 100%}
 }
}
@keyframes rs-enter{from{opacity:.82;transform:translateY(13px)}to{opacity:1;transform:translateY(0)}}
@keyframes rs-reveal{from{opacity:.84;transform:translateY(14px)}to{opacity:1;transform:translateY(0)}}
@keyframes rs-expand{from{opacity:.84;transform:translateY(-3px)}to{opacity:1;transform:translateY(0)}}
@keyframes rs-bar{from{transform:scaleX(.85)}to{transform:scaleX(1)}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto} .motion-progress{display:none}header nav a,.case-toggle,.primary,.secondary,.button{transition:none!important} }
@media print{header{position:static;box-shadow:none}.motion-progress{display:none!important}main *{animation:none!important;transform:none!important}}
"""
JS = """
(() => {
 const nav=document.querySelector('header nav');
 if(!nav)return;
 const links=Array.from(nav.querySelectorAll('a[href^="#"]')).filter(a=>document.getElementById(a.hash.slice(1)));
 const sections=links.map(a=>document.getElementById(a.hash.slice(1)));
 if(!sections.length)return;
 const bar=document.querySelector('.motion-progress');
 const header=document.querySelector('header');
 let queued=false;
 function update(){
  queued=false;
  const root=document.documentElement;
  const maximum=root.scrollHeight-window.innerHeight;
  if(bar){bar.value=maximum>0?Math.max(0,Math.min(100,window.scrollY/maximum*100)):0;bar.hidden=false;}
  const offset=(getComputedStyle(header).position==='sticky'?header.getBoundingClientRect().height:0)+Math.min(110,window.innerHeight*.2);
  let active=-1;
  sections.forEach((section,i)=>{if(section.getBoundingClientRect().top<=offset)active=i;});
  if(maximum>0&&window.scrollY>=maximum-2)active=sections.length-1;
  links.forEach((link,i)=>{if(i===active)link.setAttribute('aria-current','location');else link.removeAttribute('aria-current');});
 }
 function schedule(){if(!queued){queued=true;requestAnimationFrame(update);}}
 window.addEventListener('scroll',schedule,{passive:true});
 window.addEventListener('resize',schedule,{passive:true});
 window.addEventListener('hashchange',schedule);
 if('ResizeObserver' in window){new ResizeObserver(schedule).observe(document.body);}
 update();
})();
"""
