const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--no-proxy-server']}); const p=await b.newPage({extraHTTPHeaders:{Authorization:'Bearer '+process.env.TOKEN}});
await p.goto(process.env.BASE+'/?noboot'); await p.waitForTimeout(1500);
const all=await p.evaluate(()=>{ const s=new Set(); for(const w of WSTAGE.workers){ [w.name,w.wf,w.desc,w.sched,w.block,...(w.steps||[])].forEach(x=>x&&s.add(x)); if(w.sched) s.add('Next run '+w.sched); } return [...s].filter(t=>AURORA_LANG&&true); });
const W=await p.evaluate(all=>{ return all.filter(t=>!(t in AURORA_AR_WORK.D)); },all); console.log(W.join('\n')); await b.close();})();
