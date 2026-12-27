// Chromium against the RUNNING stack, started empty. argv: base-ip mode(setup|verify|change|read); env CODE, PW, SHOTS
// setup: the wizard. verify: who sees which desktop. change, read: the Settings screen and its effect on every desktop.
const {chromium}=require('playwright'), net=require('net');
const [ip,mode]=process.argv.slice(2), {CODE,PW,SHOTS}=process.env, PORT=18765+(process.pid%700), BASE='http://127.0.0.1:'+PORT;
const fwd=net.createServer(c=>{ const u=net.connect(8765,ip); c.pipe(u).pipe(c); c.on('error',()=>u.destroy()); u.on('error',()=>c.destroy()); });
let fails=0; const ok=(n,c,x='')=>{ if(!c) fails++; console.log((c?'PASS':'FAIL')+'  '+n+(x?'  ('+x+')':'')); };
const errs=[], outside=[];
async function page(b){ const pg=await (await b.newContext({viewport:{width:1280,height:800}})).newPage(); pg.setDefaultTimeout(60000);
 pg.on('pageerror',e=>errs.push(String(e).slice(0,160)));
 pg.on('console',m=>{ if(m.type()==='error'&&!/status of (401|403|409)/.test(m.text())) errs.push(m.text().slice(0,160)); });
 pg.on('request',r=>{ const u=r.url(); if(!u.startsWith('data:')&&!u.startsWith('blob:')&&new URL(u).host!=='127.0.0.1:'+PORT) outside.push(u); });
 return pg; }
const post=(pg,path,body)=>pg.evaluate(async([p,b])=>{ const r=await fetch(p,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}); return [r.status,await r.json()]; },[path,body]);
const good=()=>({code:CODE,workspace:'Second Try',desktops:['Lab','Yard'],model:'stand-in',owner:{name:'Eve X',email:'eve@acme.test',username:'eve',password:PW},people:[]});
const shot=(pg,n)=>SHOTS?pg.screenshot({path:SHOTS+'/'+n+'.png'}):null;
async function setup(b){
 const pg=await page(b);
 await pg.goto(BASE+'/'); ok('empty server: an unsigned browser lands on setup', new URL(pg.url()).pathname==='/setup', pg.url());
 await pg.waitForFunction(()=>window.__setupReady); await pg.waitForSelector('.wz2-step[data-step="welcome"]'); await pg.waitForTimeout(1500);
 const go=(sel)=>pg.locator('.wz2 '+sel).first().click(), step=()=>pg.evaluate(()=>(document.querySelector('.wz2-step')||{dataset:{}}).dataset.step);
 // the wizard redraws itself on a field's change event, which can swallow the click that follows: blur first, then repeat until the step moves
 const blur=async()=>{ await pg.evaluate(()=>document.activeElement&&document.activeElement.blur()); await pg.waitForTimeout(400); };
 const click=async(sel,done)=>{ for(let n=0;n<5;n++){ await blur(); await go(sel); await pg.waitForTimeout(500); if(await done()) return; } throw new Error('no effect: '+sel); };
 const next=async()=>{ const from=await step(); await click('[data-wz2="next"]',async()=>await step()!==from); };
 const to=async id=>{ const i=await pg.evaluate(id=>WIZ.steps.indexOf(id),id); await click(`.wz2-rail [data-wz2="goto"][data-v="${i}"]`,async()=>await step()===id); };
 await next(); await go('[data-wz2="path"][data-v="company"]'); await next();
 await pg.fill('[data-wz2q="name"]','Acme Robotics'); await next();
 await pg.fill('[data-wz2q="oname"]','Omar Haddad'); await pg.fill('[data-wz2q="oemail"]','omar@acme.test');
 await to('desks'); await go('[data-wz2="dkadd"]'); await pg.keyboard.type('Quality'); await blur();
 await to('models'); await pg.selectOption('[data-srv="model"]','stand-in-large'); await shot(pg,'1-model');
 await to('review');
 await pg.fill('[data-srv="code"]','wrong'); await pg.fill('[data-srv="user"]','omar'); await pg.fill('[data-srv="pass"]',PW);
 const person=async(i,n,d)=>{ await pg.fill(`[data-srv="${i}.name"]`,n+' Test'); await pg.fill(`[data-srv="${i}.username"]`,n.toLowerCase()); await pg.fill(`[data-srv="${i}.email"]`,n.toLowerCase()+'@acme.test'); await pg.fill(`[data-srv="${i}.password"]`,PW); await pg.selectOption(`[data-srv="${i}.desktop"]`,d); };
 await person(0,'Lena','Plant'); await pg.click('[data-srvadd]'); await person(1,'Pete','Finance'); await pg.click('[data-srvadd]'); await person(2,'Moe','Plant'); await pg.click('[data-srvadd]'); await person(3,'Vic','Plant'); await pg.selectOption('[data-srv="3.role"]','Viewer');
 await go('[data-wz2="finish"]');
 await pg.waitForFunction(()=>/refused/.test((document.querySelector('[data-srvwhy]')||{}).textContent||''));
 ok('wrong code: the wizard shows the rule', (await pg.textContent('[data-srvwhy]'))==='setup refused: the setup code is wrong', await pg.textContent('[data-srvwhy]'));
 await pg.fill('[data-srv="code"]',CODE); await branded(pg,'.wz2','wizard review step'); await shot(pg,'2-review');
 pg.on('response',async r=>{ if(r.url().endsWith('/setup')&&r.request().method()==='POST'&&r.status()>=500) console.log('## POST /setup answered '+r.status()+' '+await r.text().catch(()=>'')); });
 await Promise.all([pg.waitForURL(BASE+'/',{timeout:200000}), go('[data-wz2="finish"]')]);
 await pg.waitForSelector('form#f');
 ok('Finish creates the workspace and shows the sign-in page', true);
}
async function signIn(b,user){
 const pg=await page(b); await pg.goto(BASE+'/');
 if(!await pg.locator('form#f').count()){ ok(user+': the served sign-in page', false, pg.url()); return pg; }
 await pg.fill('[name=username]',user); await pg.fill('[name=password]',PW);
 await Promise.all([pg.waitForNavigation({waitUntil:'load'}), pg.click('button')]);
 await pg.waitForSelector('#wkB',{state:'attached'}); await pg.waitForTimeout(1500);
 return pg; }
/* Brand rules on what is on screen now: Inter 500 or 600, DM Mono for data, no em dash, no slash as punctuation. */
const brandOn=(pg,root)=>pg.evaluate(root=>{ const bad=[], W=document.createTreeWalker(document.querySelector(root),NodeFilter.SHOW_TEXT); let n, seen=0;
 while(n=W.nextNode()){ const e=n.parentElement, t=n.nodeValue.trim(); if(!t||/^(SCRIPT|STYLE|TEMPLATE|OPTION)$/.test(e.tagName)||!e.getClientRects().length) continue;
  const c=getComputedStyle(e); if(c.visibility==='hidden') continue; seen++; const f=c.fontFamily.split(',')[0].replace(/["']/g,'').trim();
  if(!((f==='Inter'&&(c.fontWeight==='500'||c.fontWeight==='600'))||f==='DM Mono')||/\u2014| \/ /.test(t)) bad.push(f+' '+c.fontWeight+' '+t.slice(0,40)); }
 return {seen,bad:bad.slice(0,6)}; },root);
const branded=async(pg,root,name)=>{ const r=await brandOn(pg,root); ok('brand: '+name, r.seen>0&&!r.bad.length, r.bad.length?r.bad.join(' | '):r.seen+' texts'); };
const DESKS=['plant','finance','quality','personal'];
/* What each desktop DOES now, asked from the signed-in page, not what the settings screen says. */
async function effects(pg,want,label){
 let good=0;
 for(const d of DESKS){
  const said=(await post(pg,'/say',{text:'show status',desktop:d}))[1].said||'';
  const m=(await post(pg,'/model/ask',{text:'hello',desktop:d}))[1];
  const v=(await pg.evaluate(async()=>(await fetch('/workspace')).json())).desktops;
  const k=d==='personal'?Object.keys(v).find(k=>k.startsWith('p_')):d;
  const got=[said.endsWith('air-gapped'), m.model, (v[k]||{}).worker_answer];
  const asked=(m.said||'').includes('Asked for '+want[1]+'.');
  const n=(got[0]===want[0])+(got[1]===want[1]&&asked)+(got[2]===want[2]); good+=n;
  ok(label+': '+d+' does '+n+' of 3', n===3, JSON.stringify(got));
 }
 console.log('## '+label+': '+good+' of 12 desktop effects as set');
}
const CHANGED=[true,'stand-in','refuse-only'];
async function openSettings(pg){
 const en=pg.locator('#enter'); if(await en.isVisible()) await en.click();
 await pg.waitForSelector('#gate',{state:'detached'}).catch(()=>{}); await pg.waitForTimeout(1200);
 await pg.click('#dock [data-dock="settings"]'); await pg.waitForSelector('[data-aset-row]'); }
const values=p=>p.$$eval('[data-aset-key]',l=>Object.fromEntries(l.map(e=>[e.dataset.asetKey,[e.value,!e.disabled]])));
async function change(b){
 const omar=await signIn(b,'omar'), pete=await signIn(b,'pete');
 await effects(omar,[false,'stand-in-large','in-scope'],'as set up by the wizard');
 await openSettings(omar); await openSettings(pete);
 const before=await values(omar);
 ok('Settings shows the model the wizard chose', before['sys.model'][0]==='stand-in-large', JSON.stringify(before['sys.model']));
 let loads=0; pete.on('load',()=>loads++);
 for(const [k,v] of [['sys.airgap','true'],['sys.model','stand-in'],['aur.worker_answer','refuse-only']]){
  const done=omar.waitForResponse(r=>r.url().endsWith('/settings')&&r.request().method()==='POST');
  await omar.selectOption(`[data-aset-key="${k}"]`,v); const res=await done, out=await res.json();
  ok('Owner changes '+k+' on the served screen', res.status()===200&&out.changed===true, res.status()+' '+JSON.stringify(out)); }
 await pete.waitForFunction(()=>document.querySelector('[data-aset-key="sys.model"]')?.value==='stand-in',null,{timeout:30000});
 ok('a second person\'s open screen shows the change with no reload', loads===0);
 ok('a Member\'s controls are disabled', Object.values(await values(pete)).every(v=>!v[1]||v===undefined)||!(await values(pete))['sys.airgap'][1], JSON.stringify(await values(pete)));
 const no=(await post(pete,'/settings',{key:'sys.airgap',value:false})); ok('a Member\'s change is refused by the API', no[0]===409, JSON.stringify(no));
 await branded(omar,'[data-aset]','Settings window'); await shot(omar,'4-settings');
 await effects(omar,CHANGED,'after the change, no restart');
 /* a question asked after the change is answered by the new model, on screen */
 const a=(await post(omar,'/say',{text:'What is slipping today?',desktop:'finance'}))[1];
 const j=await omar.evaluate(async id=>{ for(let i=0;i<40;i++){ const b=await (await fetch('/board?desktop=finance')).json(); const j=b.jobs.find(x=>x.id===id); if(j&&j.state==='done') return j; await new Promise(r=>setTimeout(r,500)); } return null; },a.job);
 ok('a question asked after the change reaches the new model', !!j&&(j.answer||'').includes('Asked for stand-in.'), j&&j.answer);
}
async function read(b){
 const omar=await signIn(b,'omar'); await openSettings(omar);
 const v=await values(omar);
 ok('after down and up the screen shows the 3 values', v['sys.airgap'][0]==='true'&&v['sys.model'][0]==='stand-in'&&v['aur.worker_answer'][0]==='refuse-only', JSON.stringify(v));
 await effects(omar,CHANGED,'after down and up');
 await omar.reload(); await omar.waitForFunction(()=>window.SLICE); const en=omar.locator('#enter'); if(await en.isVisible()) await en.click(); await omar.waitForTimeout(1500);
 for(const app of ['work','decide','ledger']){
  await omar.evaluate(a=>{ document.querySelectorAll('.win [data-close]').forEach(x=>x.click()); const t=document.createElement('button'); t.dataset.liveOpen=a; document.body.appendChild(t); t.click(); t.remove(); },app);
  await omar.waitForSelector(`.win [data-live="${app}"]`); await omar.waitForTimeout(900);
  await branded(omar,`.win [data-live="${app}"]`,app); await shot(omar,'5-'+app); }
}
/* back to a connected, answering workspace, on the same Settings window, before Buzz and the jobs */
async function revert(b){
 const omar=await signIn(b,'omar'); await openSettings(omar);
 for(const [k,v] of [['sys.airgap','false'],['aur.worker_answer','in-scope']]){
  const done=omar.waitForResponse(r=>r.url().endsWith('/settings')&&r.request().method()==='POST');
  await omar.selectOption(`[data-aset-key="${k}"]`,v); const res=await done; ok('Owner sets '+k+' back to '+v, res.status()===200, res.status()); }
}
async function verify(b){
 const want={lena:['Plant','Personal'],pete:['Finance','Personal'],omar:['Finance','Plant','Quality','Personal']};
 for(const u of Object.keys(want)){
  const pg=await signIn(b,u);
  const en=pg.locator('#enter'); if(await en.isVisible()) await en.click();
  await pg.waitForTimeout(1200);
  await pg.evaluate(()=>document.getElementById('wkB').click()); await pg.waitForTimeout(500);
  const shown=await pg.evaluate(()=>[...document.querySelectorAll('.wk-card')].filter(e=>e.getClientRects().length).map(e=>(e.querySelector('.wk-cn')||e).textContent.trim()));
  ok(u+' sees only their desktops in the switcher', JSON.stringify(shown)===JSON.stringify(want[u]), JSON.stringify(shown));
  await shot(pg,'3-'+u);
  const api=await pg.evaluate(async()=>(await (await fetch('/desktops')).json()).desktops);
  ok(u+': /desktops gives the same', JSON.stringify(api)===JSON.stringify(want[u].map(x=>x.toLowerCase())), JSON.stringify(api));
  if(u==='lena'){
   const r=await pg.evaluate(async()=>{ const r=await fetch('/state?desktop=finance'); return [r.status,(await r.json()).error]; });
   ok('lena is refused on finance, by name of the rule', r[0]===403&&r[1]==='no such desktop', JSON.stringify(r));
   const n=await pg.evaluate(()=>[window.COMPANY.n,document.body.innerText.includes('Fabline')]);
   ok('the page carries the workspace name', n[0]==='Acme Robotics'&&!n[1], JSON.stringify(n));
   const m=await post(pg,'/model/ask',{text:'hello',desktop:'plant'}); ok('lena asks the model', m[0]===200, JSON.stringify(m));
   const w=await post(pg,'/setup',Object.assign(good(),{code:'nope'})); ok('wrong code after setup: named rule', w[1].error==='setup refused: the setup code is wrong', JSON.stringify(w));
   const s=await post(pg,'/setup',good()); ok('setup cannot run twice', s[0]===409&&s[1].error==='setup refused: this workspace is already set up', JSON.stringify(s).slice(0,200));
  }
  await pg.context().close();
 }
}
(async()=>{ await new Promise(r=>fwd.listen(PORT,'127.0.0.1',r));
 const b=await chromium.launch({args:['--no-proxy-server']});
 try{ if(mode==='setup'){ await setup(b); await verify(b); } else if(mode==='verify') await verify(b); else if(mode==='change') await change(b); else if(mode==='revert') await revert(b); else await read(b); }
 catch(e){ ok('the run finished', false, String(e).split('\n').slice(0,3).join(' ')); }
 ok('no page errors or console errors', !errs.length, errs.slice(0,3).join(' | ')); ok('no outside requests', !outside.length, outside.slice(0,3).join(' '));
 console.log('browser checks failed: '+fails); await b.close(); fwd.close(); process.exit(fails?1:0); })();
