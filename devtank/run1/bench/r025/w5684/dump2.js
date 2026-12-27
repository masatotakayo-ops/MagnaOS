const {chromium}=require('playwright'); const T=JSON.parse(process.env.TOKS), B=process.env.BASE;
(async()=>{ const b=await chromium.launch(); const c=await b.newContext({viewport:{width:1280,height:800},extraHTTPHeaders:{Authorization:'Bearer '+T.lena}});
 const p=await c.newPage(); await p.goto(B+'/?noboot'); await p.waitForTimeout(2500);
 await p.click('text=Enter AURORA OS'); await p.waitForTimeout(2500); console.log('gate', await p.locator('#gate').isVisible()); await p.click('#dock [aria-label="Ask AURORA"]'); await p.waitForTimeout(1500);
 console.log(await p.evaluate(()=>{ const out=[]; for(const root of document.querySelectorAll('#cbar,#bar,#dock')){ const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT); let n; while((n=w.nextNode())){ const e=n.parentElement; const t=n.nodeValue.trim(); if(/[A-Za-z]/.test(t)&&e.checkVisibility({opacityProperty:true,visibilityProperty:true})&&!e.closest('script,style')) out.push(t); }
   root.querySelectorAll('[placeholder],[aria-label],[title],[data-tip]').forEach(e=>{ if(e.checkVisibility()) for(const a of ['placeholder','aria-label','title','data-tip']) if(e.hasAttribute(a)) out.push('@'+e.getAttribute(a)); }); } return JSON.stringify([...new Set(out)]); }));
 await p.screenshot({path:'ask.png'}); await b.close(); })();
