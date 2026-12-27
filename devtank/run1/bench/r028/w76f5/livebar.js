const {chromium}=require('playwright'); const BASE=process.argv[2]||process.env.BASE;
(async()=>{ const b=await chromium.launch(); const c=await b.newContext({viewport:{width:320,height:640}}); const p=await c.newPage();
 await p.addInitScript(()=>localStorage.setItem('aurora.lang','ar')); await p.goto(BASE+'/'); await p.fill('[name=username]','lena'); await p.fill('[name=password]',process.env.PW); await Promise.all([p.waitForNavigation(),p.click('button')]); await p.waitForTimeout(3000);
 if(await p.locator('#enter').isVisible()) await p.click('#enter'); await p.waitForTimeout(2000);
 console.log(JSON.stringify(await p.evaluate(()=>[...document.querySelectorAll('#bar button, #bar .r, #bar .l, #bar')].filter(e=>e.checkVisibility()).map(e=>{ const r=e.getBoundingClientRect(); return [e.tagName,e.id,String(e.className),Math.round(r.left),Math.round(r.right),e.clientWidth,e.scrollWidth,getComputedStyle(e).padding,e.textContent.trim().slice(0,6)]; }))));
 await p.screenshot({path:'shots/bar320.png'}); await b.close(); })();
