const {chromium}=require('playwright');const B=process.env.BASE,T=JSON.parse(process.env.TOKS);
(async()=>{const b=await chromium.launch({args:['--no-proxy-server']});const c=await b.newContext({viewport:{width:1280,height:800},extraHTTPHeaders:{Authorization:'Bearer '+T.ada}});const p=await c.newPage();
await p.goto(B+'/');await p.waitForTimeout(1500);await p.locator('#gate .btn').first().click();await p.waitForTimeout(2200);
console.log(JSON.stringify(await p.evaluate(()=>AURORA_APPS())));
console.log(await p.evaluate(()=>Object.keys(window).filter(k=>/AURORA|toast|WIZ|APPS/i.test(k)).join()));
await b.close();})();
