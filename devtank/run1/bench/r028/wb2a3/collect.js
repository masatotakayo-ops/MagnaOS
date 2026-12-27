const {chromium}=require('playwright'); const fs=require('fs'); const L=require('./lib.js');
(async()=>{const b=await chromium.launch({args:['--no-proxy-server']}); const all=fs.existsSync('strings.json')?JSON.parse(fs.readFileSync('strings.json')):{};
for(const name of process.argv.slice(2)){
 const c=await b.newContext({viewport:{width:1280,height:800},extraHTTPHeaders:{Authorization:'Bearer '+process.env.TOKEN}}); const p=await c.newPage(); const errs=[]; p.on('pageerror',x=>errs.push(String(x).slice(0,100)));
 await p.goto(process.env.BASE+'/?noboot'); await sleep(p,1500);
 await p.evaluate(()=>{ const g=document.querySelector('#gate'); if(g&&g.checkVisibility()) g.querySelector('.btn').click(); }); await p.waitForTimeout(2500);
 let n=0; const r=await L.walk(p,name,async(st,root)=>{ for(const x of await p.evaluate(`(${L.scanIn})(${JSON.stringify(root)})`)){ const k=x.t; if(!all[k]){ all[k]={s:name,kind:x.kind}; n++; } } },Number(process.env.CAP||160),Number(process.env.MS||80000));
 console.log(name,'new strings',n,'clicks',r.clicks,r.left?'CAPPED':'',errs.slice(0,2).join(' '));
 fs.writeFileSync('strings.json',JSON.stringify(all,null,0)); await c.close(); }
await b.close();})();
const sleep=(p,ms)=>p.waitForTimeout(ms);
