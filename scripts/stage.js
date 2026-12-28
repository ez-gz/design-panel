/* where options are drawn: used by the bench (one component) and by the live viewer (all of them) */
window.OPT={list:[],add(o){this.list.push(o)}};window.OPENED=0;
{const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const ctxFor=host=>({w:host.clientWidth,host,refresh(){},back(){host.querySelector(':scope > .sub:last-child')?.remove()},
 open(title,render,o={}){ // a page one tap deeper; a page with views opens on the chosen one
  if(!render&&o.views){const v=o.views[o.at||0];o={...o,bleed:v.bleed};render=(r,c)=>v.render(r,c)}
  const s=el('div','sub'),n=el('div','stage-nav'),b=el('button','','‹'),r=el('div','root'+(o.bleed?' bleed':''));b.type='button';b.setAttribute('aria-label','Back');b.onclick=()=>s.remove();
  n.append(b,el('span','navt',title||''));s.append(n,r);host.append(s);window.OPENED++;render(r,ctxFor(host))}});
window.show=(id,component)=>{const host=document.getElementById('opt'),o=OPT.list.find(x=>x.id===id&&(!component||x.component===component));if(!o)return{h:0};host.innerHTML='';const r=el('div','root'+(o.bleed?' bleed':''));host.append(r);o.render(r,ctxFor(host));return{h:Math.ceil(r.getBoundingClientRect().height)}}}
