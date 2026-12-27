const L=require('./lib'); const [url,tok,ask]=process.argv.slice(2);
(async()=>{const b=await L.chromium.launch(); const c=await b.newContext({viewport:{width:1440,height:900}});
await c.route('**/*',async q=>{ if(!q.request().url().startsWith(url)) return q.abort(); const h={...q.request().headers(),authorization:'Bearer '+tok};
 const res=await q.fetch({headers:h}); if(new URL(q.request().url()).pathname==='/'){ let t=await res.text(); t=L.hook(t).replace('window.__inv={','window.__inv={job:id=>{const o=WORK.find(o=>o.id===id); return o&&o.s;},'); return q.fulfill({response:res,body:t}); } return q.fulfill({response:res}); });
const p=await c.newPage(); await p.goto(url+'/?noboot'); await p.waitForTimeout(2000); await p.click('#enter'); await p.waitForTimeout(1500);
await p.evaluate(a=>SLICE.ask(a),ask); await p.evaluate(()=>__inv.open('work'));
let last=null; const t0=Date.now();
while(Date.now()-t0<150000){ const s=await p.evaluate(()=>__inv.job('J1')); if(s!==last){ console.log('t='+Math.round((Date.now()-t0)/1000)+'s page says J1:',s); last=s; if(s==='done') break; } await p.waitForTimeout(2000); }
await b.close();})();
