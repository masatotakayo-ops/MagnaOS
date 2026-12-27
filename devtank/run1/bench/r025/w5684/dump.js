const {chromium}=require('playwright'); const T=JSON.parse(process.env.TOKS), B=process.env.BASE;
(async()=>{ const b=await chromium.launch(); const c=await b.newContext({viewport:{width:1280,height:800},extraHTTPHeaders:{Authorization:'Bearer '+T.lena}});
 const p=await c.newPage(); await p.route(B+'/?noboot',async rt=>{ const r=await rt.fetch(); await rt.fulfill({response:r,body:(await r.text()).replace('window.SLICE={','window.__t={open,st,apps:()=>Object.keys(APPS)};window.SLICE={')}); });
 await p.goto(B+'/?noboot'); await p.waitForTimeout(2500);
 const dump=sel=>p.evaluate(sel=>{ const out=[]; for(const root of document.querySelectorAll(sel)){ const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT); let n; while((n=w.nextNode())){ const e=n.parentElement; const t=n.nodeValue.trim(); if(t&&e.checkVisibility({opacityProperty:true,visibilityProperty:true})&&!e.closest('script,style')) out.push(t); }
   root.querySelectorAll('[placeholder],[aria-label],[title],[data-tip]').forEach(e=>{ if(e.checkVisibility()) for(const a of ['placeholder','aria-label','title','data-tip']) if(e.hasAttribute(a)) out.push('@'+a+'='+e.getAttribute(a)); }); } return [...new Set(out)]; },sel);
 console.log('BODY',JSON.stringify(await dump('body')));
 await p.evaluate(()=>SLICE.pull()); await p.evaluate(()=>fetch('/say',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:'Chase the delayed shipment in line3_shipment.json with SolderCo and tell Plant leads'})})); await p.waitForTimeout(3000);
 for(const id of ['work','decide','ledger']){ await p.evaluate(id=>__t.open(id),id); await p.waitForTimeout(900); console.log(id,JSON.stringify(await dump('.win[data-id="'+id+'"], .win[data-id="work"]'))); }
 console.log('WINS',await p.evaluate(()=>[...document.querySelectorAll('.win')].map(w=>w.dataset.id)), await p.evaluate(()=>__t.apps()).then(a=>a.join(' ')));
 await p.evaluate(()=>{ for(const id in __t.st.wins) document.querySelector('.win[data-id="'+id+'"] [data-act="close"], .win[data-id="'+id+'"] .x')?.click(); });
 console.log('BUTTONS',await p.evaluate(()=>[...document.querySelectorAll('#bar button,#dock button,#cbar button')].map(e=>(e.id||e.className)+':'+(e.getAttribute('aria-label')||e.innerText)).join(' | ')));
 await p.screenshot({path:'home.png'}); await b.close(); })();
