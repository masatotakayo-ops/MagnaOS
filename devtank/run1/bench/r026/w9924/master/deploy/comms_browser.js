// Chromium against the RUNNING stack. argv: project. env: PW. Inbox, Calendar, and Files on the served page.
const {chromium}=require('playwright'), net=require('net'), {execFileSync}=require('child_process'), path=require('path');
const P=process.argv[2], PHASE=process.argv[3]||'use', PW=process.env.PW, SHOTS=process.env.SHOTS, PORT=18100+(process.pid%700), BASE='http://127.0.0.1:'+PORT;
const sh=(...a)=>execFileSync('docker',a,{encoding:'utf8'}).trim();
const C=['compose','-p',P,'-f',path.join(__dirname,'compose.yaml'),'--env-file',path.join(__dirname,'.env')];
const cid=s=>sh(...C,'ps','-a','-q',s), ip=s=>sh('inspect','-f','{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}',cid(s));
const state=s=>sh('inspect','-f','{{.State.Status}}',cid(s)), sleep=ms=>new Promise(r=>setTimeout(r,ms));
const inSlice=(...a)=>sh(...C,'exec','-T','-e','PYTHONDONTWRITEBYTECODE=1','slice',...a);
let target=ip('slice');
const fwd=net.createServer(c=>{ const u=net.connect(8765,target); c.pipe(u).pipe(c); c.on('error',()=>u.destroy()); u.on('error',()=>c.destroy()); });
let fails=0, total=0; const ok=(n,c,x='')=>{ total++; if(!c) fails++; console.log((c?'PASS':'FAIL')+'  '+n+(x!==''?'  ('+String(x).slice(0,200)+')':'')); };
const errs=[], outside=[], during=[]; let outage=false;
async function signIn(b,user){
 const pg=await (await b.newContext({viewport:{width:1280,height:800}})).newPage(); pg.setDefaultTimeout(20000);
 pg.on('pageerror',e=>(outage?during:errs).push(String(e).slice(0,160)));
 pg.on('console',m=>{ if(m.type()==='error'&&!outage&&!/status of (401|403|409|503)/.test(m.text())) errs.push(m.text().slice(0,160)); });
 pg.on('request',r=>{ const u=r.url(); if(!u.startsWith('data:')&&!u.startsWith('blob:')&&new URL(u).host!=='127.0.0.1:'+PORT) outside.push(u); });
 await pg.goto(BASE+'/'); await pg.fill('[name=username]',user); await pg.fill('[name=password]',PW);
 await Promise.all([pg.waitForNavigation({waitUntil:'load'}), pg.click('button')]);
 await pg.waitForFunction(()=>window.SLICE); const en=pg.locator('#enter'); if(await en.isVisible()) await en.click();
 await pg.waitForSelector('#gate',{state:'detached'}).catch(()=>{}); await pg.waitForTimeout(1500); return pg; }
const api=(pg,p,body)=>pg.evaluate(async([p,b])=>{ const r=await fetch(p,b?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}:{}); return [r.status,await r.json()]; },[p,body]);
async function openApp(pg,app){
 await pg.evaluate(a=>{ document.querySelectorAll('.win [data-close]').forEach(x=>x.click()); setTimeout(()=>{ const t=document.createElement('button'); t.dataset.liveOpen=a; document.body.appendChild(t); t.click(); t.remove(); },500); },app);
 const sel=app==='decide'?'.win [data-live="decide"]':`.win [data-cm="${app}"]`;
 await pg.waitForSelector(sel); await pg.waitForTimeout(900); return pg.locator(sel); }
const text=async(pg,app)=>(await pg.locator(`.win [data-cm="${app}"]`).innerText()).replace(/\s+/g,' ');
const until=async(pg,fn,ms=20000)=>{ const t=Date.now(); while(Date.now()-t<ms){ try{ if(await fn()) return true; }catch(e){} await pg.waitForTimeout(500); } return false; };
/* a yes or a no given on the served Decide window, to the newest hold whose title starts so */
async function decide(pg,start,yes){
 const b=(await api(pg,'/board'))[1], d=[...b.decide].reverse().find(x=>x.title.startsWith(start));
 if(!d){ ok('Decide holds: '+start,false,JSON.stringify(b.decide.map(x=>x.title))); return; }
 const w=await openApp(pg,'decide'), card=w.locator(`[data-slice="${d.id}"]`); await card.waitFor();
 await card.locator(yes?'[data-slice-ok]':'[data-slice-no]').click();
 ok((yes?'Approve':'Reject')+' on the served Decide window: '+start, await until(pg,async()=>!(await api(pg,'/board'))[1].decide.some(x=>x.id===d.id)), d.id); }
const brandOn=(pg,app)=>pg.evaluate(app=>{ const bad=[], W=document.createTreeWalker(document.querySelector(`.win [data-cm="${app}"]`),NodeFilter.SHOW_TEXT); let n, seen=0;
 while(n=W.nextNode()){ const e=n.parentElement, t=n.nodeValue.trim(); if(!t||!e.getClientRects().length) continue;
  const c=getComputedStyle(e), f=c.fontFamily.split(',')[0].replace(/["']/g,'').trim(); seen++;
  if(!((f==='Inter'&&(c.fontWeight==='500'||c.fontWeight==='600'))||f==='DM Mono')||/\u2014| \/ /.test(t)) bad.push(f+' '+c.fontWeight+' '+t.slice(0,40)); }
 return {seen,bad:bad.slice(0,5)}; },app);
const shot=(pg,n)=>SHOTS?pg.screenshot({path:SHOTS+'/'+n+'.png'}):null;
const SAMPLE=/Fabline|SolderCo order|Kenji|Halden|Oven 2|Mei Tan|Inbox agent/;

async function calendar(pg){
 let w=await openApp(pg,'calendar');
 ok('Calendar opens empty, named stand-in, no sample meetings', /No events yet/.test(await text(pg,'calendar'))&&/Stand-in calendar/.test(await text(pg,'calendar'))&&!SAMPLE.test(await text(pg,'calendar')), await text(pg,'calendar'));
 await w.locator('[data-cm-in="title"]').fill('Heater swap'); await w.locator('[data-cm-in="start"]').fill('2026-12-28T06:00'); await w.locator('[data-cm-in="end"]').fill('2026-12-28T10:00');
 await w.locator('[data-cm-book]').click();
 ok('an event added on screen is on screen and in the API', await until(pg,async()=>/Heater swap/.test(await text(pg,'calendar')))&&(await api(pg,'/comms/calendar'))[1].events.length===1);
 const bad=await api(pg,'/comms/event',{title:'x',start:'2026-12-28T10:00',end:'2026-12-28T06:00'}); ok('an event that ends before it starts: 409', bad[0]===409, bad[1].error);
 const br=await brandOn(pg,'calendar'); ok('brand: Calendar', br.seen>0&&!br.bad.length, br.bad.join('|')||br.seen+' texts'); await shot(pg,'calendar');
 for(const yes of [false,true]){
  w=await openApp(pg,'calendar'); await w.locator('[data-cm-unbook]').click();
  await until(pg,async()=>(await api(pg,'/board'))[1].decide.some(x=>x.title.startsWith('Remove the event')));
  ok('Remove waits: the event is still there before the answer', (await api(pg,'/comms/calendar'))[1].events.length===1);
  await decide(pg,'Remove the event',yes);
  await openApp(pg,'calendar');
  const n=(await api(pg,'/comms/calendar'))[1].events.length; ok((yes?'after Approve the event is gone':'after Reject the event stays')+' on screen', n===(yes?0:1)&&/Heater swap/.test(await text(pg,'calendar'))===!yes, n); }
}
async function files(pg){
 let w=await openApp(pg,'files');
 ok('Files opens empty, named stand-in', /This folder is empty/.test(await text(pg,'files'))&&/Stand-in file service/.test(await text(pg,'files'))&&!SAMPLE.test(await text(pg,'files')), await text(pg,'files'));
 await w.locator('[data-cm-in="folder"]').fill('reports'); await w.locator('[data-cm-mkdir]').click();
 ok('Make folder on screen', await until(pg,()=>w.locator('[data-cm-dir="reports"]').count()));
 await w.locator('[data-cm-dir="reports"]').click(); await until(pg,async()=>/Folder reports/.test(await text(pg,'files')));
 await w.locator('[data-cm-upload]').setInputFiles({name:'yield.csv',mimeType:'text/csv',buffer:Buffer.from('line,yield\n3,97.4\n<img src=x onerror=window.PWNED=1>\n')});
 ok('Upload a file', await until(pg,()=>w.locator('[data-cm-file="yield.csv"]').count()));
 await w.locator('[data-cm-file="yield.csv"]').click();
 ok('open shows the bytes as text, markup not run', await until(pg,()=>w.locator('[data-cm-text]').count())&&(await w.locator('[data-cm-text]').innerText()).includes('3,97.4')&&!(await pg.evaluate(()=>window.PWNED)));
 const br=await brandOn(pg,'files'); ok('brand: Files', br.seen>0&&!br.bad.length, br.bad.join('|')||br.seen+' texts'); await shot(pg,'files');
 inSlice('python','-c',"import glob,os;r=glob.glob('/data/plant/world/files')[0];os.symlink('/data/escaped',r+'/dangling')");
 for(const [n,p] of [['a dangling link','dangling'],['a parent path','../x'],['a dot name','.ssh']]){
  const r=await api(pg,'/comms/write',{path:p,data:'eA=='}); ok('write through '+n+': 409', r[0]===409, r[1].error); }
 ok('nothing was written outside the folder', inSlice('python','-c',"import os;print(os.path.exists('/data/escaped'),os.path.exists('/data/plant/world/x'))")==='False False');
 inSlice('python','-c',"import os;os.remove('/data/plant/world/files/dangling')");
 for(const yes of [false,true]){
  w=await openApp(pg,'files'); if(!await w.locator('[data-cm-row="yield.csv"]').count()) await w.locator('[data-cm-dir="reports"]').click();
  await w.locator('[data-cm-row="yield.csv"] [data-cm-del]').click();
  await until(pg,async()=>(await api(pg,'/board'))[1].decide.some(x=>x.title.startsWith('Delete the file')));
  await decide(pg,'Delete the file',yes);
  const n=(await api(pg,'/comms/files?path=reports'))[1].entries.length; ok(yes?'after Approve the file is gone':'after Reject the file stays', n===(yes?0:1), n); }
}
const mail=(who,subject)=>inSlice('python','-m','aurora_slice.comms','/data/plant','Stand-in mail',who,who.toLowerCase()+'@supplier.test',subject,'Where is the order?');
async function inbox(pg){
 let w=await openApp(pg,'inbox');
 ok('Inbox has no mail, named stand-in, no sample messages', /No messages have arrived/.test(await text(pg,'inbox'))&&/Stand-in mail and chat/.test(await text(pg,'inbox'))&&!SAMPLE.test(await text(pg,'inbox')), await text(pg,'inbox'));
 const a=mail('Kit','Order 17'), b=mail('Ola','Order 18');
 ok('delivered mail shows without a reload', await until(pg,async()=>/Order 17/.test(await text(pg,'inbox'))&&/Order 18/.test(await text(pg,'inbox'))));
 for(const [id,yes,body] of [[a,true,'It ships Monday.'],[b,false,'Never sent words.']]){
  w=await openApp(pg,'inbox'); await w.locator(`[data-cm-sel="${id}"]`).click(); await w.locator('[data-cm-in="reply"]').fill(body);
  await pg.waitForTimeout(2000); ok('typed reply survives the refresh', await w.locator('[data-cm-in="reply"]').inputValue()===body);
  await w.locator(`[data-cm-send="${id}"]`).click();
  await until(pg,async()=>(await api(pg,'/board'))[1].decide.some(x=>x.title.startsWith('Send this reply')));
  ok('reply waits: nothing is sent before the answer', (await api(pg,'/comms/inbox'))[1].sent.filter(s=>s.re===id).length===0);
  await decide(pg,'Send this reply',yes);
  await openApp(pg,'inbox');
  const sent=(await api(pg,'/comms/inbox'))[1].sent.filter(s=>s.re===id).length;
  ok(yes?'after Approve the reply shows as sent':'after Reject nothing is sent', sent===(yes?1:0)&&(await text(pg,'inbox')).includes('Reply sent by lena')&&(await text(pg,'inbox')).includes(body)===yes, sent); }
}
/* a real message through the real Buzz relay: the group by an admin's yes, then a job's send by Lena's yes */
async function chat(pg,ada){
 await api(ada,'/board?desktop=plant'); const g=(await api(ada,'/board?desktop=plant'))[1].decide.find(x=>x.title.startsWith('Set up the group Plant'));
 ok('an admin\'s yes sets up the Buzz group: 200', !!g&&(await api(ada,'/decide',{id:g.id,decision:'approve',desktop:'plant'}))[0]===200, g&&g.title);
 const said=await api(pg,'/say',{text:'Chase the delayed shipment in line3_shipment.json with SolderCo and tell Plant leads'});
 await until(pg,async()=>(await api(pg,'/board'))[1].decide.some(x=>x.title.startsWith('Start the worker')),15000);
 const w0=(await api(pg,'/board'))[1].decide.find(x=>x.title.startsWith('Start the worker'));
 if(w0) await api(pg,'/decide',{id:w0.id,decision:'approve'});
 await until(pg,async()=>(await api(pg,'/board'))[1].decide.some(x=>x.title.startsWith('Send to')),30000);
 const s=(await api(pg,'/board'))[1].decide.find(x=>x.title.startsWith('Send to'));
 ok('the job waits to post in the group', !!s, JSON.stringify(said));
 if(s) await api(pg,'/decide',{id:s.id,decision:'approve'});
 await openApp(pg,'inbox');
 ok('the message read back from Buzz shows in Inbox', await until(pg,async()=>/Chasing SolderCo/.test(await text(pg,'inbox')),30000), (await api(pg,'/comms/inbox'))[1].chat.length+' chat, '+(await api(pg,'/comms/inbox'))[1].chat_down);
 const br=await brandOn(pg,'inbox'); ok('brand: Inbox', br.seen>0&&!br.bad.length, br.bad.join('|')||br.seen+' texts'); await shot(pg,'inbox');
}
async function outages(pg){
 const id=mail('Kit','Order 17'); mail('Ola','Order 18');
 const h=(await api(pg,'/comms/reply',{id,text:'It ships Monday.'}))[1].held;
 ok('seed: one reply approved', (await api(pg,'/decide',{id:h,decision:'approve'}))[0]===200, h);
 outage=true;
 sh(...C,'stop','buzz'); await openApp(pg,'inbox');
 ok('Buzz stopped: Inbox says the group chat cannot be read and drops the old message', await until(pg,async()=>/group chat cannot be read/.test(await text(pg,'inbox'))&&!/Chasing SolderCo/.test(await text(pg,'inbox')),40000), await text(pg,'inbox'));
 ok('Buzz stopped: mail still shows', /Order 17/.test(await text(pg,'inbox')));
 ok('Buzz was still stopped after those checks', state('buzz')==='exited', state('buzz')); sh(...C,'start','buzz');
 ok('Buzz back: the message returns', await until(pg,async()=>/Chasing SolderCo/.test(await text(pg,'inbox')),60000));
 /* seed one event and one file, so a restart has something of each kind to keep */
 await api(pg,'/comms/event',{title:'Kept event',start:'2026-12-29T09:00',end:'2026-12-29T10:00'});
 await api(pg,'/comms/write',{path:'kept.txt',data:'a2VwdA=='});
 const before={};
 for(const [app,mark] of [['inbox','Order 17'],['calendar','Kept event'],['files','kept.txt']]){
  await openApp(pg,app); before[app]=await until(pg,async()=>(await text(pg,app)).includes(mark));
  sh(...C,'stop','slice');
  const gone=await until(pg,async()=>/cannot reach its service/.test(await text(pg,app))&&!(await text(pg,app)).includes(mark),30000);
  ok('server stopped: '+app+' says so and shows no old rows', before[app]&&gone, await text(pg,app));
  ok('server still stopped after that check', state('slice')==='exited', state('slice'));
  sh(...C,'start','slice'); target=ip('slice');
  ok('server back: '+app+' shows its saved row again', await until(pg,async()=>(await text(pg,app)).includes(mark),90000));
 }
 const inb=(await api(pg,'/comms/inbox'))[1];
 ok('after restarts, each kind reads back', inb.mail.length===2&&inb.sent.length===1&&(await api(pg,'/comms/calendar'))[1].events.length===1&&(await api(pg,'/comms/file?path=kept.txt'))[1].text==='kept', inb.mail.length+' mail, '+inb.sent.length+' sent');
 outage=false;
}
(async()=>{ await new Promise(r=>fwd.listen(PORT,'127.0.0.1',r));
 const b=await chromium.launch({args:['--no-proxy-server']});
 try{
  const ada=await signIn(b,'ada'), lena=await signIn(b,'lena');
  if(PHASE==='use'){
   await calendar(lena); await files(lena); await inbox(lena); await chat(lena,ada);
   const vic=await signIn(b,'vic'), pete=await signIn(b,'pete');
   ok('a Viewer reads the calendar: 200', (await api(vic,'/comms/calendar'))[0]===200);
   for(const [p,body] of [['event',{title:'x',start:'2026-12-28T06:00',end:'2026-12-28T10:00'}],['write',{path:'v.txt',data:'eA=='}],['reply',{id:'m1',text:'x'}]]){
    const r=await api(vic,'/comms/'+p,body); ok('a Viewer may not '+p+': 409', r[0]===409, r[1].error); }
   const r=await api(pete,'/comms/inbox?desktop=plant'); ok('a person of another desktop: 403', r[0]===403, r[1].error);
   const u=await pg401(); ok('no sign-in: 401', u===401, u);
  } else { await chat(lena,ada); await outages(lena); }
 }catch(e){ ok('the run finished', false, String(e).split('\n').slice(0,4).join(' ')); }
 if(during.length) console.log('seen while a service was stopped, not part of the verdict: '+during.slice(0,4).join(' | '));
 ok('no page errors or console errors', !errs.length, errs.slice(0,3).join(' | ')); ok('no outside requests', !outside.length, outside.slice(0,3).join(' '));
 console.log('comms browser: '+total+' checks, '+fails+' failed'); await b.close(); fwd.close(); process.exit(fails?1:0); })();
function pg401(){ return new Promise(r=>require('http').get(BASE+'/comms/inbox',res=>{ res.resume(); r(res.statusCode); })); }
