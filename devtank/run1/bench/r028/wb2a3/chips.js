/* In Arabic, pressing a schedule suggestion must set that schedule. */
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--no-proxy-server']}); const p=await b.newPage({viewport:{width:1280,height:800},extraHTTPHeaders:{Authorization:'Bearer '+process.env.TOKEN}});
await p.addInitScript(()=>localStorage.setItem('aurora.lang','ar')); await p.goto(process.env.BASE+'/?noboot'); await p.waitForTimeout(1500);
await p.evaluate(()=>AURORA_OPEN('flows')); await p.waitForTimeout(1200);
let good=0;
for(let i=0;i<4;i++){
 const r=await p.evaluate(async i=>{ const w=document.querySelector('.win[data-id="flows"]'), c=w.querySelector('[data-flsch]').closest('[data-fl]'), s=ms=>new Promise(r=>setTimeout(r,ms));
   c.querySelector('[data-flsch]').click(); await s(500); const bt=c.querySelectorAll('.tk-se-s button')[i]; const shown=bt.textContent; bt.click(); await s(900);
   return {shown, refused:!!c.querySelector('.tk-se-bad'), label:c.querySelector('.fl-sch').textContent.trim()}; },i);
 console.log(JSON.stringify(r)); if(!r.refused&&/[\u0600-\u06FF]/.test(r.shown)) good++; else { await p.evaluate(()=>AURORA_OPEN('flows')); }
}
console.log((good===4?'PASS':'FAIL')+' Arabic schedule suggestions that set a schedule: '+good+' of 4'); await b.close(); process.exit(good===4?0:1);})();
