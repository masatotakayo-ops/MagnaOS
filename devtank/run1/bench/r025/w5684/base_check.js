/* On the unchanged base: what a Member who may not approve is shown, and what the floating chat bar sends. */
const {chromium}=require('playwright'); const T=JSON.parse(process.env.TOKS), B=process.env.BASE;
const REQ='Chase the delayed shipment in line3_shipment.json with SolderCo and tell Plant leads';
const open=async(b,who)=>{ const c=await b.newContext({viewport:{width:1280,height:800},extraHTTPHeaders:{Authorization:'Bearer '+T[who]}}); const p=await c.newPage();
 p.posts=[]; p.on('request',r=>{ if(r.method()==='POST') p.posts.push(new URL(r.url()).pathname); });
 await p.route(B+'/',async rt=>{ const r=await rt.fetch(); await rt.fulfill({response:r,body:(await r.text()).replace('window.SLICE={','window.__o=open; window.SLICE={')}); });
 await p.goto(B+'/'); await p.waitForTimeout(1200); await p.click('#gate .btn'); await p.waitForTimeout(2500); return p; };
(async()=>{ const b=await chromium.launch(); const p=await open(b,'lena');
 await p.click('#dock [data-dock="aurora"]'); await p.fill('#cbar .cb-in',REQ); await p.press('#cbar .cb-in','Enter'); await p.waitForTimeout(3000);
 console.log('chat bar: POSTs sent', JSON.stringify(p.posts), 'holds on the server', await p.evaluate(async()=>(await (await fetch('/board')).json()).decide.length));
 await p.evaluate(async q=>fetch('/say',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:q})}),REQ);
 const m=await open(b,'mo'); await m.evaluate(()=>window.__o('decide')); await m.waitForTimeout(3000);
 console.log('mo (Member, not the asker): approve buttons in Decide', await m.locator('.win[data-id="decide"] [data-slice-ok]').count());
 const st=await m.evaluate(async()=>{ const b=await (await fetch('/board')).json(); const r=await fetch('/decide',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:b.decide[0].id,decision:'approve'})}); return r.status+' '+await r.text(); });
 console.log('mo approve at the door:', st); await b.close(); })();
