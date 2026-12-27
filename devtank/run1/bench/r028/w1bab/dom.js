const {chromium}=require('playwright');const B=process.env.BASE,T=JSON.parse(process.env.TOKS);
(async()=>{const b=await chromium.launch({args:['--no-proxy-server']});const c=await b.newContext({viewport:{width:1280,height:800},extraHTTPHeaders:{Authorization:'Bearer '+T.ada}});const p=await c.newPage();
await p.goto(B+'/');await p.waitForTimeout(1500);await p.locator('#gate .btn').first().click();await p.waitForTimeout(2000);
await p.evaluate(()=>AURORA_OPEN('store'));await p.waitForTimeout(800);
console.log(await p.evaluate(()=>{const w=document.querySelector('.win[data-id="store"]');const m=new Map();for(const e of w.querySelectorAll('*'))for(const n of e.childNodes)if(n.nodeType===3&&n.nodeValue.trim()){const k=e.tagName+'.'+e.className+' < '+e.parentElement.className;if(!m.has(k))m.set(k,[0,n.nodeValue.trim().slice(0,70)]);m.get(k)[0]++;}return [...m].map(x=>x[1][0]+'\t'+x[0]+'\t'+x[1][1]).join('\n');}));
await b.close();})();
