// Run against a RUNNING staging stack: node measure.js <slice-ip> <keycloak-ip> <STAGING_PASSWORD>
// Passes: two controls with every data call blocked, the same session after Ask (decision open),
// a fresh page reload (decision open), the same session after both approvals, a reload after them.
const L=require('./lib'),fs=require('fs');
const [SIP,KIP,PW]=process.argv.slice(2);
const URL_='http://slice:8765';
(async()=>{
 const r=await fetch(`http://${KIP}:8080/realms/aurora/protocol/openid-connect/token`,{method:'POST',body:new URLSearchParams({grant_type:'password',client_id:'aurora',username:'lena',password:PW})});
 const tok=(await r.json()).access_token; if(!tok) throw new Error('no token');
 const b=await L.chromium.launch({args:[`--host-resolver-rules=MAP slice ${SIP}`,'--no-proxy-server']});
 const errors=[], outside=[], calls=[];
 async function open(blocked){
  const c=await b.newContext({viewport:{width:1440,height:900}});
  await c.route('**/*',async q=>{ const u=new URL(q.request().url());
   if(u.protocol==='data:'||u.protocol==='blob:') return q.continue();
   if(u.host!=='slice:8765'){ outside.push(u.host); return q.abort(); }
   const h={...q.request().headers(),authorization:'Bearer '+tok};
   if(u.pathname==='/'){ const res=await q.fetch({url:`http://${SIP}:8765/`,headers:{...h,host:'slice:8765'}}); if(res.status()!==200) throw new Error('page '+res.status()); return q.fulfill({response:res,body:L.hook(await res.text())}); }
   if(blocked) return q.abort();
   calls.push(q.request().method()+' '+u.pathname);
   const res=await q.fetch({url:`http://${SIP}:8765${u.pathname}${u.search}`,headers:{...h,host:'slice:8765'}});
   return q.fulfill({response:res}); });
  const p=await c.newPage(); p.on('pageerror',e=>errors.push(String(e)));
  await p.goto(URL_+'/?noboot'); await p.waitForTimeout(2000); await p.click('#enter'); await p.waitForTimeout(1500); return p;
 }
 const state=async p=>p.evaluate(async()=>await (await fetch('/state?after=-1')).json());
 const walk=async(p,S)=>{const t={}; for(const id of S) t[id]=await L.text(p,id); return t;};
 const c1=await open(true), c2=await open(true);
 const S=await L.screens(c1); console.log('screens',S.length);
 const [k1,k2]=await Promise.all([walk(c1,S),walk(c2,S)]); console.log('controls done');
 const out={screens:S,control:[k1,k2],pass:{},state:{},calls:{},errors,outside};
 for(const u of ['ada']){ const t=(await (await fetch(`http://${KIP}:8080/realms/aurora/protocol/openid-connect/token`,{method:'POST',body:new URLSearchParams({grant_type:'password',client_id:'aurora',username:u,password:PW})})).json()).access_token;
  const g=await (await b.newContext()).newPage(); const res=await g.request.get(`http://${SIP}:8765/state?desktop=plant`,{headers:{authorization:'Bearer '+t,host:'slice:8765'}}); console.log('admin visit',res.status());
  for(const id of (await res.json()).open){ const a=await g.request.post(`http://${SIP}:8765/decide`,{headers:{authorization:'Bearer '+t,host:'slice:8765','content-type':'application/json'},data:{id,decision:'approve',desktop:'plant'}}); console.log('admin approves',id,a.status()); } }
 const p=await open(false);
 calls.length=0; await p.waitForTimeout(3000); out.calls.on_load=calls.slice();
 const ask='Chase the delayed shipment in line3_shipment.json with SolderCo and tell Plant leads';
 await p.keyboard.press('Control+k'); await p.fill('#cmdIn',ask); await p.press('#cmdIn','Enter'); await p.waitForTimeout(3000);
 out.calls.ask=calls.slice();
 out.state.open=await state(p); calls.length=0;
 out.pass.session_open=await walk(p,S); out.calls.while_browsing=calls.slice(); console.log('session, decision open');
 const r1=await open(false); out.pass.reload_open=await walk(r1,S); console.log('reload, decision open'); await r1.context().close();
 for(let i=0;i<4;i++){ const s=await state(p); if(!s.open.length) break; await p.evaluate(id=>SLICE.approve(id),s.open[0]); await p.waitForTimeout(3500); }
 out.state.done=await state(p); console.log('job',JSON.stringify(out.state.done.jobs));
 out.pass.session_done=await walk(p,S); console.log('session, job done');
 const r2=await open(false); out.pass.reload_done=await walk(r2,S); console.log('reload, job done');
 fs.writeFileSync('measured.json',JSON.stringify(out)); await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
