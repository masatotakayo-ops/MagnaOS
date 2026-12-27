// Shared by places_backing.js and places_check.js: a loopback forwarder to the slice container, sign-in, open a window.
const {chromium}=require('playwright'), net=require('net'), cp=require('child_process');
const P=process.env.PROJECT, D=process.env.DEPLOY, PW=process.env.PW, PORT=18900+(process.pid%500), BASE='http://127.0.0.1:'+PORT;
const compose=(args,input)=>cp.execSync(`docker compose -p ${P} -f ${D}/compose.yaml --env-file ${D}/.env ${args}`,{input,stdio:['pipe','pipe','pipe'],timeout:120000}).toString();
const ip=()=>cp.execSync(`docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' ${compose('ps -q slice').trim()}`).toString().trim();
let addr=null;
const fwd=net.createServer(c=>{ const u=net.connect(8765,addr); c.pipe(u).pipe(c); c.on('error',()=>u.destroy()); u.on('error',()=>c.destroy()); });
const R={fails:0}; const ok=(n,c,x='')=>{ if(!c) R.fails++; console.log((c?'PASS':'FAIL')+'  '+n+(x!==''?'  ('+String(x).replace(/\s+/g,' ').slice(0,240)+')':'')); return c; };
const errs=[], outside=[];
async function start(){ addr=ip(); await new Promise(r=>fwd.listen(PORT,'127.0.0.1',r)); return chromium.launch(); }
async function signIn(b,user,desk){ const p=await (await b.newContext({viewport:{width:1440,height:900},timezoneId:'UTC'})).newPage(); p.setDefaultTimeout(30000);
 p.on('pageerror',e=>errs.push(String(e).slice(0,200)));
 p.on('console',m=>{ if(m.type()==='error'&&!/status of (401|403|409|503)|ERR_(FAILED|EMPTY_RESPONSE|CONNECTION)/.test(m.text())) errs.push(m.text().slice(0,200)); });
 p.on('response',async r=>{ const u=new URL(r.url()); if(/^\/(inbox|calendar|files)/.test(u.pathname)&&(r.request().method()==='POST'||r.status()!==200)) console.log('  .. '+r.request().method()+' '+u.pathname+u.search+' '+r.status()+' '+(await r.text().catch(()=>'')).slice(0,200)); });
 p.on('request',r=>{ const u=r.url(); if(!u.startsWith(BASE)&&!/^(data|blob):/.test(u)) outside.push(u); });
 await p.goto(BASE+'/?noboot'); await p.fill('[name=username]',user); await p.fill('[name=password]',PW);
 errs.length=0; await Promise.all([p.waitForNavigation(),p.click('button')]);
 await p.goto(BASE+'/?noboot'+(desk?'&desktop='+desk:'')); await p.waitForFunction(()=>window.SLICE); await p.click('#enter'); await p.waitForTimeout(1800);
 return p; }
async function show(p,app){ await p.evaluate(()=>document.querySelectorAll('.win [data-close]').forEach(b=>b.click())); await p.waitForTimeout(600); await p.keyboard.press('Escape');
 await p.evaluate(a=>{ const b=document.createElement('button'); b.dataset.liveOpen=a; document.body.appendChild(b); b.click(); b.remove(); },app); await p.waitForTimeout(1500); }
const winText=p=>p.evaluate(()=>{ const w=[...document.querySelectorAll('.win')].pop(); return w?w.innerText.replace(/\s+/g,' '):''; });
const api=(p,path,body)=>p.evaluate(async([u,b])=>{ const r=await fetch(u,b?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}:{}); return [r.status,await r.json()]; },[path,body||null]);
const until=async(p,fn,secs=40)=>{ const t=Date.now(); for(;;){ const v=await fn().catch(()=>false); if(v||Date.now()-t>secs*1000) return v; await p.waitForTimeout(700); } };
const done=()=>{ console.log(R.fails+' failed'); fwd.close(); };
module.exports={start,signIn,show,winText,api,until,ok,done,compose,errs,outside,R,reip:()=>{ addr=ip(); }};
