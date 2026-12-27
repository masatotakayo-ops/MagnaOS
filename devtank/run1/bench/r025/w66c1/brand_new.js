const {chromium}=require('playwright'); const base=process.argv[2];
const SCAN=(root)=>{ const out={fam:new Set(),w:new Set(),dash:[],slash:[],n:0};
 for(const e of document.querySelector(root).querySelectorAll('*')){ if(!e.getClientRects().length) continue;
  const own=[...e.childNodes].filter(c=>c.nodeType===3).map(c=>c.textContent).join('').trim()||(e.matches('input,select')?(e.value||''):'');
  if(!own) continue; out.n++; const c=getComputedStyle(e); out.fam.add(c.fontFamily.split(',')[0].replace(/['"]/g,'')); out.w.add(c.fontWeight);
  if(own.includes('\u2014')) out.dash.push(own.slice(0,60)); if(/[A-Za-z] ?\/ ?[A-Za-z]/.test(own.replace(/\b(Africa|America|Asia|Europe|Pacific)\/\w+/g,'').replace(/\b[\w-]+(\.[\w-]+)+\/\S+/g,''))) out.slash.push(own.slice(0,60)); }
 return {n:out.n,fam:[...out.fam],w:[...out.w],dash:out.dash,slash:out.slash}; };
let bad=0; const errs=[], outside=[];
const judge=(name,r)=>{ const ok=r.n>0&&r.fam.every(f=>['Inter','DM Mono'].includes(f))&&r.w.every(w=>['400','500','600'].includes(w))&&!r.dash.length&&!r.slash.length;
 console.log((ok?'PASS':'FAIL')+'  '+name+' '+JSON.stringify(r)); if(!ok) bad++; };
(async()=>{ const b=await chromium.launch({args:['--no-proxy-server']}); const p=await b.newPage({viewport:{width:1280,height:800}});
 p.on('pageerror',e=>errs.push(String(e).slice(0,150))); p.on('request',r=>{ const u=r.url(); if(!u.startsWith(base)&&!u.startsWith('data:')&&!u.startsWith('blob:')) outside.push(u); });
 await p.goto(base+'/?noboot'); await p.click('#enter'); await p.waitForTimeout(800); await p.click('#dock [data-dock="settings"]'); await p.waitForSelector('[data-aset-row]');
 judge('Settings window', await p.evaluate(SCAN,'[data-aset]'));
 await p.goto(base+'/setup'); await p.waitForFunction(()=>window.__setupReady); await p.waitForTimeout(800);
 const n=await p.evaluate(()=>WIZ.steps.length);
 for(let i=0;i<n;i++){ await p.evaluate(()=>document.activeElement&&document.activeElement.blur());
  await p.evaluate(i=>{ const e=document.querySelector(`.wz2-rail [data-wz2="goto"][data-v="${i}"]`); if(e) e.click(); },i); await p.waitForTimeout(300);
  const shown=await p.evaluate(()=>(document.querySelector('.wz2-step')||{dataset:{}}).dataset.step);
  judge('setup step '+i+' (shown '+shown+')', await p.evaluate(SCAN,'.wz2')); }
 console.log('page errors '+errs.length+', outside requests '+outside.length+', failed screens '+bad, errs.slice(0,3), outside.slice(0,3));
 await b.close(); process.exit(bad||errs.length||outside.length?1:0); })();
