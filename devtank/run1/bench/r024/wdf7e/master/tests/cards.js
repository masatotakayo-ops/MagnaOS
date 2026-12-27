// argv: url token request. Prints what the Work card says next to what the server holds.
const {chromium}=require('playwright'); const [url,tok,ask]=process.argv.slice(2);
(async()=>{ const b=await chromium.launch(); const c=await b.newContext();
 await c.route('**/*',async q=>{ if(!q.request().url().startsWith(url)) return q.abort();
  const res=await q.fetch({headers:{...q.request().headers(),authorization:'Bearer '+tok}});
  if(new URL(q.request().url()).pathname!=='/') return q.fulfill({response:res});
  // test hook only, added in the browser: read one card of the mockup's own WORK list
  q.fulfill({response:res,body:(await res.text()).replace('window.SLICE={','window.__card=id=>WORK.find(o=>o.id===id);window.__decide=()=>APPS.decide.body();window.SLICE={')}); });
 const p=await c.newPage(); const errs=[]; p.on('pageerror',e=>errs.push(String(e)));
 const card=()=>p.evaluate(()=>{ const o=__card('J1'); return o&&{s:o.s,sim:!!o.sim,g:o.g}; });
 const soon=async want=>{ for(let i=0;i<30;i++){ const o=await card(); if(o&&o.s===want) return o; await p.waitForTimeout(500); } return await card(); };
 await p.goto(url+'/?noboot'); await p.waitForFunction(()=>window.__card);
 const out={}; await p.evaluate(a=>SLICE.ask(a),ask); out.asked=await soon('waiting');
 await p.evaluate(()=>{ __card('J1').s='done'; }); out.forced=await soon('waiting');      // a page that lies is corrected
 await p.reload(); await p.waitForFunction(()=>window.__card); out.reloaded=await soon('waiting');  // nothing typed
 out.decideAfterReload=await p.evaluate(()=>__decide().includes('data-slice="D1"'));
 out.errors=errs; console.log(JSON.stringify(out)); await b.close(); })();
