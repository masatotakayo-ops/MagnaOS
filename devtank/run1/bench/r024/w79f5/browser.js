// Drives the served Settings window. env: BASE, ADA, PETE (tokens), MODE=change|read
const {chromium}=require('playwright');
(async()=>{
 const {BASE,ADA,PETE,MODE,SHOT}=process.env, b=await chromium.launch(), out={errors:[],outside:[]};
 async function screen(tok){
  const c=await b.newContext({viewport:{width:1280,height:800},extraHTTPHeaders:{Authorization:'Bearer '+tok}});
  await c.route('**/*',r=>{ const u=r.request().url(); if(u.startsWith(BASE)||u.startsWith('data:')||u.startsWith('blob:')) return r.continue(); out.outside.push(new URL(u).host); r.abort(); });
  const p=await c.newPage(); p.on('pageerror',e=>out.errors.push(String(e)));
  await p.goto(BASE+'/?noboot'); await p.click('#enter'); await p.waitForSelector('#gate',{state:'detached'}); await p.click('#dock [data-dock="settings"]'); await p.waitForSelector('[data-aset-row]'); return p; }
 const values=p=>p.$$eval('[data-aset-key]',l=>Object.fromEntries(l.map(e=>[e.dataset.asetKey,[e.value,!e.disabled]])));
 const ada=await screen(ADA), pete=await screen(PETE);
 let loads=0; pete.on('load',()=>loads++);
 out.ada_before=await values(ada); out.pete_before=await values(pete);
 if(MODE==='change'){
  for(const [k,v] of [['sys.airgap','true'],['sys.model','stand-in-b'],['aur.worker_answer','refuse-only']]){
   const done=ada.waitForResponse(r=>r.url().endsWith('/settings')&&r.request().method()==='POST');
   await ada.selectOption(`[data-aset-key="${k}"]`,v); const res=await done; out['post '+k]=[res.status(),await res.json()]; }
  const t=Date.now();
  await pete.waitForFunction(()=>document.querySelector('[data-aset-key="sys.model"]')?.value==='stand-in-b',null,{timeout:15000});
  out.pete_saw_it_after_ms=Date.now()-t; out.pete_reloads=loads; out.pete_after=await values(pete); }
 await ada.locator('[data-aset]').screenshot({path:SHOT});
 console.log(JSON.stringify(out)); await b.close();
})().catch(e=>{ console.log(JSON.stringify({fail:String(e).slice(0,600)})); process.exit(1); });
