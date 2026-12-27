const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--no-proxy-server']}); const p=await b.newPage({viewport:{width:1280,height:800},extraHTTPHeaders:{Authorization:'Bearer '+process.env.TOKEN}});
await p.goto(process.env.BASE+'/?noboot'); await p.waitForTimeout(1500); await p.evaluate(()=>TEACH.start()); await p.waitForTimeout(14000); await p.screenshot({path:'shots/teach_rec.png'});
await p.evaluate(()=>TEACH.finish()); await p.waitForTimeout(6000); await p.screenshot({path:'shots/teach_card.png'});
console.log(await p.evaluate(()=>[...document.querySelectorAll('#tkCard,#tkPill,#tkChips,#tkGlow')].map(e=>e.id+': '+e.innerText.slice(0,500)).join('\n')));
await b.close();})();
