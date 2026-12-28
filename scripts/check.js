// node check.js <component>...: draws its three options, taps everything, prints problems, writes o/<component>-<a|b|c>.png. Must end ALL OK.
// Run in the run folder with serve.py up. panel.json "variants": [{"name":"mi"},{"name":"km","js":"RT.unit='km'"}] draws each option once per variant.
const fs=require('fs'),{launch,base}=require('./browser.js'),cfg=JSON.parse(fs.readFileSync('panel.json','utf8')),W=cfg.width||390,V=cfg.variants||[{name:''}],MINT=cfg.min_text||12,MINB=cfg.min_tap||44;
const inspect=([MINT,MINB])=>{const R=document.querySelector('#opt').getBoundingClientRect(),out=new Set,root=document.querySelector('#opt .root'),own=e=>[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());
 for(const e of root.querySelectorAll('*')){const g=e.getBoundingClientRect(),cs=getComputedStyle(e);if(!g.width||cs.visibility==='hidden')continue;
  if((g.right>R.right+1||g.left<R.left-1)&&!e.closest('[data-hscroll]')&&own(e))out.add('outside the phone: '+e.textContent.trim().slice(0,30));
  if(own(e)){let f=parseFloat(cs.fontSize);const s=e.closest('svg');if(s&&s.viewBox.baseVal&&s.viewBox.baseVal.width)f*=s.getBoundingClientRect().width/s.viewBox.baseVal.width;if(f<MINT-.1)out.add(`text ${f.toFixed(1)}px: `+e.textContent.trim().slice(0,30))}
  if(e.tagName==='BUTTON'&&g.height<MINB-.5)out.add(`tap ${g.height.toFixed(0)}px high: `+(e.getAttribute('aria-label')||e.textContent).trim().slice(0,30))}
 const T=[...root.querySelectorAll('*')].filter(e=>own(e)&&getComputedStyle(e).visibility!=='hidden'&&+getComputedStyle(e).opacity>.05).map(e=>{const r=document.createRange();r.selectNodeContents(e);const g=r.getBoundingClientRect();return{t:e.textContent.trim(),x:g.left,y:g.top,X:g.right,Y:g.bottom,e}}).filter(t=>t.X>t.x);
 for(let i=0;i<T.length;i++)for(let j=i+1;j<T.length;j++){const a=T[i],b=T[j];if(a.e.contains(b.e)||b.e.contains(a.e))continue;const w=Math.min(a.X,b.X)-Math.max(a.x,b.x),h=Math.min(a.Y,b.Y)-Math.max(a.y,b.y);if(w>2&&h>5)out.add(`overlap: "${a.t.slice(0,18)}" and "${b.t.slice(0,18)}"`)}
 for(const t of T)if(/undefined|NaN|\bnull\b|Infinity/.test(t.t))out.add('bad value: '+t.t.slice(0,40));return[...out].slice(0,14)};
(async()=>{const b=await launch();let bad=0;
for(const c of process.argv.slice(2))for(const[vi,v]of V.entries()){const main=vi===0,p=await b.newPage({viewport:{width:W,height:844},deviceScaleFactor:2}),err=[];p.on('pageerror',e=>err.push(e.message));p.on('console',m=>m.type()==='error'&&!/favicon/.test(m.location().url)&&err.push(m.text()));
 await p.goto(`${base}/bench.html?c=${c}`);await p.waitForTimeout(250);if(v.js)await p.evaluate(v.js);
 const meta=await p.evaluate(()=>OPT.list.map(({id,name,idea,cost,fixes,component})=>({id,name,idea,cost,fixes,component})));
 if(main){if(meta.map(m=>m.id).join('')!=='abc'){console.log(c,'NEEDS exactly 3 options with ids a, b, c; has',meta.map(m=>m.id).join()||'none',err.slice(0,2).join(' | '));bad++}if(!await p.evaluate(()=>OPT.now?.page&&OPT.now.box?.length===4)){console.log(c,'NEEDS OPT.now={page,box}');bad++}for(const m of meta)if(m.component!==c||!m.name||!m.idea||!m.cost){console.log(c,m.id,'missing component, name, idea or cost');bad++}}
 for(const m of meta){err.length=0;let r;try{r=await p.evaluate(id=>show(id),m.id)}catch(e){console.log(c,m.id,v.name,'ERROR',e.message.split('\n')[0]);bad++;continue}await p.waitForTimeout(120);
  const q=await p.evaluate(inspect,[MINT,MINB]);let taps=0,opened=0;
  if(main){await p.setViewportSize({width:W,height:Math.max(844,r.h)});await p.locator('#opt').screenshot({path:`o/${c}-${m.id}.png`,animations:'disabled'});await p.setViewportSize({width:W,height:844});m.h=r.h;if(r.h>900)q.push('taller than 900: '+r.h);
   const n=Math.min(40,await p.locator('#opt .root button').count());for(let i=0;i<n;i++)try{const was=await p.evaluate(()=>OPENED);await p.evaluate(i=>document.querySelectorAll('#opt .root button')[i]?.click(),i);taps++;await p.waitForTimeout(25);if(await p.evaluate(()=>OPENED)>was)opened++;await p.evaluate(id=>show(id),m.id)}catch(e){q.push('tap error: '+e.message.split('\n')[0])}}
  const e=[...new Set(err)].slice(0,4);if(q.length||e.length)bad++;console.log(`${c} ${m.id} ${v.name} ${r.h}px`+(main?` taps ${taps}, opened ${opened}`:'')+(q.length||e.length?'\n   '+[...q,...e.map(x=>'error '+x)].join('\n   '):' ok'))}
 if(main)fs.writeFileSync(`o/${c}.json`,JSON.stringify(meta));await p.close()}
await b.close();console.log(bad?bad+' to fix':'ALL OK');process.exit(bad?1:0)})();
