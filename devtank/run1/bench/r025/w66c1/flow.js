// The merged build, after the wizard. argv: slice-ip mode(change|outage|after). env: PW, SHOTS.
// Status codes named first: unsigned 401, Member change 409, Owner change 200, model service stopped 503.
const {chromium}=require('playwright'), net=require('net');
const [ip,mode]=process.argv.slice(2), {PW,SHOTS}=process.env, BASE='http://127.0.0.1:18765';
const fwd=net.createServer(c=>{ const u=net.connect(8765,ip); c.pipe(u).pipe(c); c.on('error',()=>u.destroy()); u.on('error',()=>c.destroy()); });
let fails=0, requests=0; const ok=(n,c,x='')=>{ if(!c) fails++; console.log((c?'PASS':'FAIL')+'  '+n+(x?'  ('+x+')':'')); };
const errs=[], outside=[];
async function open(b){ const pg=await (await b.newContext({viewport:{width:1280,height:800}})).newPage(); pg.setDefaultTimeout(20000);
 pg.on('pageerror',e=>errs.push(String(e).slice(0,160)));
 pg.on('console',m=>{ if(m.type()==='error'&&!/status of (401|403|409|503)/.test(m.text())) errs.push(m.text().slice(0,160)); });
 pg.on('request',r=>{ requests++; const u=r.url(); if(!u.startsWith('data:')&&!u.startsWith('blob:')&&new URL(u).host!=='127.0.0.1:18765') outside.push(u); });
 await pg.goto(BASE+'/'); return pg; }
async function signIn(b,user){ const pg=await open(b);
 await pg.fill('[name=username]',user); await pg.fill('[name=password]',PW);
 await Promise.all([pg.waitForNavigation({waitUntil:'load'}), pg.click('button')]);
 await pg.waitForSelector('#wkB',{state:'attached'}); await pg.waitForTimeout(1500); return pg; }
const api=(pg,path,body)=>pg.evaluate(async([p,b])=>{ const r=await fetch(p,b?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}:{}); return [r.status,await r.json()]; },[path,body||null]);
async function window_(pg){ const en=pg.locator('#enter'); if(await en.isVisible()) await en.click(); await pg.waitForTimeout(800);
 await pg.click('#dock [data-dock="settings"]'); await pg.waitForSelector('[data-aset-row]'); }
const DESKS={lena:['plant','personal'],pete:['finance','personal'],omar:['plant','finance','quality','personal']};
async function effects(pages,model,air,label){
 let good=0, all=0; const seen=[];
 for(const [u,ds] of Object.entries(DESKS)) for(const d of ds){ all++;
  const m=await api(pages[u],'/model/ask',{text:'hello',desktop:d}), s=await api(pages[u],'/say',{text:'show status',desktop:d});
  const got=[m[1].model, /air-gapped$/.test(s[1].said||'')];
  if(m[0]===200&&s[0]===200&&got[0]===model&&got[1]===air) good++; else seen.push(u+' '+d+' '+JSON.stringify([m,s]).slice(0,200)); }
 ok(label+': model '+model+' and air-gap '+air+' act on every person and desktop', good===all, good+' of '+all+' '+seen.slice(0,2).join(' | ')); }
(async()=>{ await new Promise(r=>fwd.listen(18765,'127.0.0.1',r));
 const b=await chromium.launch({args:['--no-proxy-server']});
 try{
  const pages={}; for(const u of Object.keys(DESKS)) pages[u]=await signIn(b,u);
  const omar=pages.omar, lena=pages.lena;
  if(mode==='change'){
   const nobody=await open(b); let r=await api(nobody,'/settings'); ok('unsigned GET /settings is 401', r[0]===401, String(r[0]));
   await effects(pages,'stand-in-large',false,'before the change');
   r=await api(lena,'/settings',{key:'sys.airgap',value:true}); ok('a Member change is 409', r[0]===409, JSON.stringify(r));
   await window_(omar);
   for(const [k,v] of [['sys.model','stand-in-b'],['sys.airgap','true']]){
    const done=omar.waitForResponse(x=>x.url().endsWith('/settings')&&x.request().method()==='POST');
    await omar.selectOption(`[data-aset-key="${k}"]`,v); const res=await done; ok('Owner changes '+k+' on the served screen: 200', res.status()===200, JSON.stringify(await res.json())); }
   await effects(pages,'stand-in-b',true,'after the change, no restart');
   r=await api(lena,'/say',{text:'what should the plant do first today',desktop:'plant'});
   ok('an Ask job on plant after the change is accepted', r[0]===200&&!!r[1].job, JSON.stringify(r).slice(0,200));
   await lena.waitForTimeout(3000);
   const st=await api(lena,'/state?desktop=plant'); ok('the Ask job is done, with its ledger chain good', st[1].jobs&&st[1].jobs[r[1].job]==='done'&&st[1].chain_ok===true, JSON.stringify(st[1].jobs));
   if(SHOTS) await omar.screenshot({path:SHOTS+'/4-settings.png'});
  }
  if(mode==='outage'){
   let r=await api(omar,'/settings',{key:'sys.model',value:'stand-in'}); ok('model service stopped: a model change is 503', r[0]===503, JSON.stringify(r).slice(0,160));
   r=await api(omar,'/settings'); const row=(r[1].rows||[]).find(x=>x.key==='sys.model')||{};
   ok('the value is unchanged and the row says unreachable', row.value==='stand-in-b'&&row.reachable===false, JSON.stringify([row.value,row.reachable]));
  }
  if(mode==='after'){
   await effects(pages,'stand-in-b',true,'after full down and up');
   let r=await api(omar,'/settings',{key:'sys.airgap',value:true}); ok('setting the value in force writes nothing: 200 changed false', r[0]===200&&r[1].changed===false, JSON.stringify(r));
   await window_(omar); const v=await omar.$$eval('[data-aset-key]',l=>Object.fromEntries(l.map(e=>[e.dataset.asetKey,e.value])));
   ok('the served Settings screen shows the saved values', v['sys.model']==='stand-in-b'&&v['sys.airgap']==='true', JSON.stringify(v));
   for(const u of Object.keys(DESKS)){ const d=(await api(pages[u],'/desktops'))[1].desktops; ok(u+' keeps only their desktops', JSON.stringify(d)===JSON.stringify(u==='omar'?['finance','plant','quality','personal']:DESKS[u]), JSON.stringify(d)); }
   const st=await api(lena,'/state?desktop=plant'); ok('the Ask job is still done and the chain good', Object.values(st[1].jobs||{}).includes('done')&&st[1].chain_ok===true, JSON.stringify(st[1].jobs));
   r=await api(lena,'/setup',{code:process.env.CODE}); ok('setup stays closed: 409', r[0]===409, JSON.stringify(r));
  }
 }catch(e){ ok('the run finished', false, String(e).split('\n').slice(0,3).join(' ')); }
 ok('no page errors', !errs.length, errs.slice(0,3).join(' | ')); ok('no outside requests', !outside.length, outside.slice(0,3).join(' '));
 console.log('browser requests: '+requests+', failed checks: '+fails); await b.close(); fwd.close(); process.exit(fails?1:0); })();
