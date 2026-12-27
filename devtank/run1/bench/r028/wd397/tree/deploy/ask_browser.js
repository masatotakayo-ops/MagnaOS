// node ask_browser.js <url> <token> <words> [screenshot]: a person types in the served page's Ask box.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
(async()=>{
 const [url,token,words,shot]=process.argv.slice(2);
 const b=await chromium.launch(); const c=await b.newContext({viewport:{width:1440,height:900}});
 const outside=[];       // the token goes to this server only; anything else is recorded and stopped
 await c.route('**/*',r=>{ const u=r.request().url(); if(u.startsWith(url)) return r.continue({headers:{...r.request().headers(),authorization:'Bearer '+token}}); outside.push(u); return r.abort(); });
 const p=await c.newPage(); const errors=[];
 p.on('pageerror',e=>errors.push(String(e))); p.on('console',m=>{ if(m.type()==='error') errors.push(m.text()+' '+(m.location().url||'')); });
 await p.goto(url+'/?noboot'); await p.waitForFunction(()=>window.SLICE); await p.click('#enter'); await p.waitForTimeout(2500);
 await p.fill('#askIn',words); await p.press('#askIn','Enter');
 const t=p.locator('.toast',{hasText:'AURORA answered'}); await t.first().waitFor({timeout:60000});
 const toast=(await t.first().innerText()).replace(/\s+/g,' '); const job=toast.split('AURORA answered ')[1].split(' ')[0];
 await p.waitForTimeout(1500);
 const card=await p.evaluate(id=>{ const o=SLICE.card(id); return o&&[o.t,o.s,o.own,o.now]; },job);
 const win=await p.evaluate(()=>{ const w=document.querySelector('.win[data-id="work"]'); return w?w.innerText:''; });
 const pwned=await p.evaluate(()=>window.PWNED!==undefined);
 const state=await p.evaluate(()=>fetch('/state').then(r=>r.json()));
 if(shot) await p.screenshot({path:shot});
 console.log(JSON.stringify({job,toast,card,win,pwned,chain:state.chain_ok,trail:state.events.filter(e=>e.job===job).map(e=>e.type),errors,outside}));
 await b.close();
})().catch(e=>{ console.error(String(e)); process.exit(1); });
