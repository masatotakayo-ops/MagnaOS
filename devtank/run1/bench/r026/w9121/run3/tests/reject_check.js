// node reject_check.js <url> <token> <request> : a person rejects the worker's request, then the send, by the Reject button.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/opt/node22/lib/node_modules/playwright');
(async()=>{
 const [url,token,TEXT]=process.argv.slice(2), auth={Authorization:'Bearer '+token};
 const b=await chromium.launch(); const c=await b.newContext({viewport:{width:1440,height:900}});
 await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue({headers:{...r.request().headers(),...auth}}):r.abort());
 const p=await c.newPage(); const errors=[]; p.on('pageerror',e=>errors.push(String(e)));
 await p.goto(url+'/?noboot'); await p.waitForFunction(()=>window.SLICE); await p.click('#enter'); await p.waitForTimeout(2000);
 const type=async t=>{ await p.keyboard.press('Control+k'); await p.fill('#cmdIn',t); await p.press('#cmdIn','Enter'); };
 const state=async()=>(await fetch(url+'/state',{headers:auth})).json();
 const until=async f=>{ for(let i=0;i<80;i++){ const s=await state(); if(f(s)) return s; await p.waitForTimeout(100); } throw new Error('timeout'); };
 await type(TEXT); await until(s=>s.open.length===1); await type('approve the start');
 const asked=await until(s=>s.job.state==='held');
 const show=async id=>{ await p.evaluate(()=>SLICE.pull()); await p.waitForTimeout(500);
   if(!(await p.locator('[data-slice-no="'+id+'"]').isVisible().catch(()=>false))){
     await p.locator('.win[data-id="work"]').getByText('Decide',{exact:true}).first().click(); await p.waitForTimeout(800); } };
 await show(asked.open[0]);
 const first=asked.open[0], seen={approve:await p.locator('[data-slice-ok="'+first+'"]').count(),
   reject:await p.locator('[data-slice-no="'+first+'"]').count(), rejected:0};
 for(let n=0;n<4;n++){ const s=await state(); if(!s.open.length) break;
   await show(s.open[0]);
   await p.click('[data-slice-no="'+s.open[0]+'"]'); seen.rejected++; await until(t=>!t.open.includes(s.open[0])); }
 const end=await state();
 console.log(JSON.stringify({seen,job:end.job.state,sent:end.sent,open:end.open,chainOk:end.chain_ok,errors}));
 await b.close();
})().catch(e=>{ console.error(e); process.exit(1); });
