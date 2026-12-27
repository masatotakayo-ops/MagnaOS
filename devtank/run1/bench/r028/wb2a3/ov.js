const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--no-proxy-server']}); const p=await b.newPage({viewport:{width:360,height:740},extraHTTPHeaders:{Authorization:'Bearer '+process.env.TOKEN}});
await p.addInitScript(l=>localStorage.setItem('aurora.lang',l),process.env.LANG_||'ar'); await p.goto(process.env.BASE+'/?noboot'); await p.waitForTimeout(1500);
await p.evaluate(()=>{document.querySelector('#gate .btn')?.click()}); await p.waitForTimeout(2000);
for(const [id,pre] of [['settings',1],['flows',0]]){
await p.evaluate(()=>document.querySelectorAll('.win .wb [aria-label="Close"],.win .wb [aria-label="إغلاق"]').forEach(x=>x.click())); await p.waitForTimeout(500);
await p.evaluate(id=>AURORA_OPEN(id),id); await p.waitForTimeout(1200);
if(pre){ await p.evaluate(()=>[...document.querySelectorAll('.st-si')].find(x=>/AURORA/.test(x.textContent)).click()); await p.waitForTimeout(900); }
console.log(id, await p.evaluate(id=>{const w=document.querySelector('.win[data-id="'+id+'"]'); const o=[]; for(const e of w.querySelectorAll('*')){ if(!/auto|scroll/.test(getComputedStyle(e).overflowX)||e.scrollWidth<=e.clientWidth+2||!e.clientWidth) continue; const box=e.getBoundingClientRect(); const far=[...e.querySelectorAll('*')].map(c=>({c,r:c.getBoundingClientRect()})).filter(x=>x.r.width&&(x.r.left<box.left-2||x.r.right>box.right+2)).slice(0,8).map(x=>x.c.tagName+'.'+x.c.className+' '+Math.round(x.r.width)); o.push(e.className+' '+e.scrollWidth+'/'+e.clientWidth+' :: '+far.join(' | ')); } return o.join('\n'); },id));
await p.screenshot({path:'ov_'+id+'.png'}); }
await b.close();})();
