const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--no-proxy-server']}); const p=await b.newPage({viewport:{width:1280,height:800},extraHTTPHeaders:{Authorization:'Bearer '+process.env.TOKEN}});
await p.goto(process.env.BASE+'/?noboot'); await p.waitForTimeout(2000);
for(const id of process.argv.slice(2)){
 await p.evaluate(()=>document.querySelectorAll('.win [aria-label="Close"]').forEach(x=>x.click())); await p.waitForTimeout(500);
 await p.evaluate(id=>AURORA_OPEN(id),id); await p.waitForTimeout(1500);
 const t=await p.evaluate(id=>{const w=document.querySelector('.win[data-id="'+id+'"]'); if(!w) return 'NO WINDOW'; return w.innerText.replace(/\n+/g,' / ').slice(0,900)+' ||TABS '+[...w.querySelectorAll('[role=tab],.st-si,.ad-nav button,nav button,[data-etab]')].map(x=>x.textContent.trim()).join(';')},id);
 console.log('== '+id+': '+t);
 await p.screenshot({path:'shots/en_'+id+'.png'});
}
await b.close();})();
