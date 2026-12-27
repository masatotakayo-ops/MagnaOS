// node screens_mock.js <url> <token> <request>: what Work, Decide, Ledger, and the sidebar say, before and after one Ask.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/opt/node22/lib/node_modules/playwright');
(async()=>{
 const [url,token,TEXT]=process.argv.slice(2), auth={Authorization:'Bearer '+token};
 const b=await chromium.launch(); const c=await b.newContext({viewport:{width:1440,height:900}});
 await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue({headers:{...r.request().headers(),...auth}}):r.abort());
 const p=await c.newPage(); const errors=[]; p.on('pageerror',e=>errors.push(String(e)));
 const load=async()=>{ await p.goto(url+'/?noboot'); await p.waitForFunction(()=>window.SLICE); await p.click('#enter'); await p.waitForTimeout(2500); };
 const look=async id=>{ await p.evaluate(id=>{ const d=document.createElement('button'); d.dataset.open=id; document.body.appendChild(d); d.click(); d.remove(); },id); await p.waitForTimeout(900);
   return p.evaluate(()=>[...document.querySelectorAll('.win.front')].map(w=>w.innerText).join(' ').replace(/\s+/g,' ')); };
 const out={errors};
 await load(); out.empty={}; for(const id of ['work','decide','ledger']) out.empty[id]=await look(id);
 await p.fill('#askIn',TEXT); await p.press('#askIn','Enter'); await p.waitForTimeout(1500);
 await look('work'); await p.evaluate(()=>{ const o=SLICE.card&&SLICE.card('J1'); if(o){ try{ o.s='done'; o.g=8; }catch(e){} } });
 await p.waitForTimeout(12000);                        // the mockup's own progress timers run meanwhile
 out.card=await p.evaluate(()=>{ const o=SLICE.card&&SLICE.card('J1'); return o&&o.s; });
 await load(); await look('work'); out.column=await p.evaluate(()=>{ const e=document.querySelector('.win.front [data-wo="J1"]'); const s=e&&e.closest('[data-col]'); return s&&s.dataset.col; });
 out.decide=await look('decide'); out.ok=await p.locator('[data-slice-ok="D1"]').count(); out.ledger=await look('ledger');
 console.log(JSON.stringify(out)); await b.close();
})().catch(e=>{ console.error(String(e)); process.exit(1); });
