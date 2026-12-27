const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--no-proxy-server']}); const p=await b.newPage({viewport:{width:1280,height:800},extraHTTPHeaders:{Authorization:'Bearer '+process.env.TOKEN}});
const e=[];p.on('pageerror',x=>e.push(String(x)));
await p.goto(process.env.BASE+'/?noboot'); await p.waitForTimeout(2000);
console.log(await p.evaluate(()=>JSON.stringify(AURORA_APPS().map(k=>k))));
console.log(await p.evaluate(()=>[...document.querySelectorAll('#dock [data-dock],.au-side .au-it, [data-go]')].map(x=>x.dataset.dock+':'+x.textContent.trim()).slice(0,40).join(' | ')));
console.log(e.join('\n')); await b.close();})();
