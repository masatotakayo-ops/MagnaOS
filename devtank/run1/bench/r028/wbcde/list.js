const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch(); const c=await b.newContext({viewport:{width:1280,height:800},extraHTTPHeaders:{Authorization:'Bearer '+JSON.parse(process.env.TOKS).lena}});
 const p=await c.newPage(); await p.goto(process.env.BASE+'/'); await p.waitForTimeout(1500);
 console.log((await p.evaluate(()=>AURORA_APPS())).join(' '));
 console.log(await p.evaluate(()=>[...document.querySelectorAll('#bar button,#dock button,.side button,[data-dock]')].map(e=>(e.dataset.dock||'')+':'+(e.getAttribute('aria-label')||e.textContent.trim())).join(' ; ')));
 await b.close(); })();
