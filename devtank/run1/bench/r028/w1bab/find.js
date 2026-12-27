const {chromium}=require('playwright');const B=process.env.BASE,T=JSON.parse(process.env.TOKS);
(async()=>{const b=await chromium.launch({args:['--no-proxy-server']});const c=await b.newContext({viewport:{width:360,height:740},extraHTTPHeaders:{Authorization:'Bearer '+T.ada}});const p=await c.newPage();
await p.goto(B+'/');await p.waitForTimeout(1500);await p.locator('#gate .btn').first().click();await p.waitForTimeout(2000);
await p.evaluate(()=>AURORA_OPEN('compliance'));await p.waitForTimeout(700);
console.log(await p.evaluate(()=>{const w=document.querySelector('.win[data-id="compliance"] .wc');const d=(e,n)=>n>3?'':[...e.children].map(k=>'  '.repeat(n)+k.tagName+'.'+k.className+' '+Math.round(k.getBoundingClientRect().width)+' '+getComputedStyle(k).display+' '+getComputedStyle(k).gridTemplateColumns.slice(0,40)+'\n'+d(k,n+1)).slice(0,6).join('');return d(w,0)}));
await b.close();})();
