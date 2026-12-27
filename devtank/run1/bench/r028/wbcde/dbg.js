const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch(); const p=await b.newPage(); await p.goto(process.env.BASE+'/'); await p.waitForTimeout(1500);
 await p.locator('#gate .btn').first().click(); await p.waitForTimeout(2000); await p.evaluate(()=>{AURORA_LANG.set('ar');AURORA_OPEN('inbox')}); await p.waitForTimeout(2500);
 console.log(await p.evaluate(async()=>({h:[...document.querySelectorAll('[data-pl="inbox"] [data-pl-item="decide"]')].map(e=>e.innerHTML.slice(0,900)), j:(await (await fetch('/inbox')).json()).items.filter(x=>x.source==='decide')})));
 await b.close(); })();
