const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1280,height:800}}); await p.goto(process.env.BASE+'/'); await p.waitForTimeout(1500);
 await p.locator('#gate .btn').first().click(); await p.waitForTimeout(2000); await p.click('#openCmd'); await p.waitForTimeout(500); await p.fill('#cmdIn','a'); await p.fill('#cmdIn',''); await p.waitForTimeout(800);
 console.log(await p.evaluate(()=>[document.querySelector('#cmdIn').placeholder, ...[...document.querySelectorAll('#cmdList li')].map(l=>[...l.children].map(c=>c.textContent).join('~'))].join(' | ')));
 await b.close(); })();
