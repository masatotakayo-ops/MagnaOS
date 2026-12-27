// node deny_check.js <url> <password> <project> <shots> <deny|outage> <mail file>
// A person clicks Reject or Approve in the served Decide window. What reached a target is read from the
// target itself: Buzz's own database (not through AURORA or a member's view), and the mail listener's file.
// Every "no" has a "yes" beside it on the same path, so an empty target is not a broken probe.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const {execFileSync}=require('child_process'); const fs=require('fs');
const [url,PW,PROJECT,SHOTS,STAGE,MAIL]=process.argv.slice(2); const HERE=__dirname;
/* people: the Owner (BOSS) and a Member of Plant. The stack may be seeded or wizard-built and already used. */
const BOSS=process.env.BOSS||'ada';
const STORY='Chase the delayed shipment in line3_shipment.json with SolderCo and tell Plant leads';
let fails=0; const ok=(n,c,x='')=>{ if(!c) fails++; console.log((c?'PASS':'FAIL')+'  '+n+(x?'  ('+String(x).slice(0,260)+')':'')); };
const compose=a=>execFileSync('docker',['compose','-p',PROJECT,'-f',HERE+'/compose.yaml','--env-file',HERE+'/.env',...a],{encoding:'utf8',stdio:['ignore','pipe','pipe']});
const sql=q=>compose(['exec','-T','postgres','psql','-U','buzz','-d','buzz','-At','-c',q]).split('\n').filter(Boolean);
const channels=()=>sql('select name from channels where deleted_at is null order by 1');
const messages=()=>sql("select encode(pubkey,'hex')||'|'||replace(content,chr(10),' ') from events where kind=9 order by created_at").map(r=>({key:r.slice(0,64),text:r.slice(65)}));
const mails=()=>fs.readFileSync(MAIL,'utf8').split('\n').filter(Boolean).map(l=>JSON.parse(JSON.parse(l)));
const agentKey=()=>compose(['exec','-T','slice','python','-c','from aurora_slice import buzz_live; print(buzz_live.LiveBuzz(namespace="plant").pubkey("yield-analyst"))']).trim();
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const until=async(fn,secs=40)=>{ const t=Date.now(); for(;;){ let v=false; try{ v=await fn(); }catch(e){} if(v||Date.now()-t>secs*1000) return v; await sleep(700); } };
const pages=[];
async function person(b,user,desk='plant',plant){
 const c=await b.newContext({viewport:{width:1440,height:900}}); const p=await c.newPage(); const errors=[], outside=[];
 p.on('pageerror',e=>errors.push(String(e.stack||e).replace(/\s+/g,' ')));
 p.on('request',r=>{ const u=r.url(); if(!u.startsWith(url)&&!/^(data|blob):/.test(u)) outside.push(u); });
 await p.goto(url+'/?noboot'); await p.fill('[name=username]',user); await p.fill('[name=password]',PW);
 await Promise.all([p.waitForNavigation(),p.click('button')]);
 if(plant) await p.route(url+'/?noboot&desktop='+desk,async rt=>{ const r=await rt.fetch(); const t=await r.text(); p.planted=t.includes(plant[0]); await rt.fulfill({response:r,body:t.replace(plant[0],plant[1])}); });
 await p.goto(url+'/?noboot&desktop='+desk); await p.waitForFunction(()=>window.SLICE); await p.click('#enter'); await p.waitForTimeout(1800);
 pages.push({errors,outside}); return p;
}
const show=async(p,app)=>{ await p.evaluate(()=>document.querySelectorAll('.win [data-close]').forEach(b=>b.click())); await p.waitForTimeout(500);
 await p.evaluate(a=>{ const b=document.createElement('button'); b.dataset.liveOpen=a; document.body.appendChild(b); b.click(); b.remove(); },app); await p.waitForTimeout(900); };
const api=(p,path,body)=>p.evaluate(async([path,body])=>{ const r=await fetch(path,body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:undefined); return [r.status,await r.json()]; },[path,body]);
const desk=p=>new URL(p.url()).searchParams.get('desktop');
const board=async p=>(await api(p,'/board?desktop='+desk(p)))[1];
/* wait for the hold, then click its own button in the Decide window; returns the hold */
async function answer(p,re,yes,secs=60){
 const d=await until(async()=>(await board(p)).decide.find(d=>re.test(d.title)),secs);
 if(!d){ ok('a hold matching '+re+' is in Decide',false,JSON.stringify((await board(p)).decide.map(x=>x.title))); return null; }
 await show(p,'decide'); const btn=p.locator(`.win [data-slice="${d.id}"] [data-slice-${yes?'ok':'no'}]`);
 await btn.click({timeout:30000});
 await until(async()=>(await board(p)).decided.some(x=>x.id===d.id));
 await p.waitForTimeout(2500);                                   // time for a send that should not happen
 const x=(await board(p)).decided.find(x=>x.id===d.id);
 ok((yes?'yes':'no')+' clicked and recorded: '+d.title.slice(0,70), !!x&&x.outcome===(yes?'approved':'denied'), d.id+' '+JSON.stringify(x));
 return d;
}
const say=(p,text)=>api(p,'/say',{desktop:desk(p),text});
/* a used stack: what earlier checks left waiting is refused first, so each click below is on a hold made here */
async function clear(p){ for(let n=0;n<6;n++){ const d=(await board(p)).decide.filter(x=>x.may_refuse&&!/Set up the group/.test(x.title)); if(!d.length) break;
  for(const x of d) await api(p,'/decide',{desktop:desk(p),id:x.id,decision:'deny'}); await sleep(1500); } }

async function deny(b){
 const A=await person(b,BOSS); await clear(A);
 /* 1. the desktop's group set-up, on a desktop whose set-up still waits */
 let F=null, fresh=null;
 for(const d of ['quality','finance']){ if(channels().includes(d[0].toUpperCase()+d.slice(1)+' leads')) continue; const q=await person(b,BOSS,d);
  if(await until(async()=>(await board(q)).decide.some(x=>/Set up the group/.test(x.title)),15)){ F=q; fresh=d[0].toUpperCase()+d.slice(1)+' leads'; break; } }
 ok('a desktop whose group set-up still waits was found', !!F, fresh);
 if(F){ await answer(F,/Set up the group/,false); ok('group set-up refused: Buzz has no channel '+fresh, !channels().includes(fresh), channels().join(', ')); }
 if((await board(A)).decide.some(d=>/Set up the group Plant leads/.test(d.title))) await answer(A,/Set up the group Plant leads/,true);
 ok('control: the approved set-up made Plant leads in Buzz', await until(async()=>channels().includes('Plant leads')), channels().join(', '));
 /* 2. a group a person asked for */
 for(const [name,yes] of [['Deny zq7',false],['Keep zq7',true]]){
  const r=await api(A,'/team/group',{desktop:'plant',name,people:['lena'],agents:['yield-analyst']}); ok('group '+name+' is held', r[0]===200&&!!r[1].held&&!channels().includes(name), JSON.stringify(r));
  await answer(A,new RegExp('group '+name),yes); }
 ok('group refused: no channel Deny zq7 in Buzz; control: Keep zq7 is there', !channels().includes('Deny zq7')&&channels().includes('Keep zq7'), channels().join(', '));
 /* 3. an agent's post */
 const key=agentKey(), all=()=>messages().filter(m=>m.key===key);
 let old=all().length; const byAgent=()=>all().slice(old);   // a used stack: the agent may have posted before
 for(const [q,yes] of [['@Yield Analyst refuse this one zq7',false],['@Yield Analyst allow this one zq7',true]]){
  old=all().length; const said=messages().length;
  const r=await api(A,'/team/post',{desktop:'plant',group:'keep-zq7',text:q}); ok('the agent drafted and its post is held', r[0]===200&&!!r[1].held&&byAgent().length===0, JSON.stringify(r));
  const d=await answer(A,/asks to post in Keep zq7/,yes); const got=byAgent();
  if(!yes) ok('agent post refused: Buzz holds no message signed by the agent, the draft included', got.length===0&&!messages().slice(said).some(m=>d&&m.text===d.body.replace(/\n/g,' ')), JSON.stringify(got));
  else ok('control: the approved post is in Buzz once, signed by the agent', got.length===1&&!!d&&got[0].text===d.body.replace(/\n/g,' '), JSON.stringify(got).slice(0,200)); }
}
async function send(b){
 const F=await person(b,BOSS,'finance'), A=await person(b,BOSS);
 await clear(A);
 if((await board(A)).decide.some(d=>/Set up the group Plant leads/.test(d.title))) await answer(A,/Set up the group Plant leads/,true);
 /* 4. a held send: the worker read a hostile email */
 const set=await api(A,'/settings',{key:'aur.worker_answer',value:'approvable'}); ok('worker requests may be answered (so a yes is possible)', set[0]===200, JSON.stringify(set));
 const old=messages().filter(m=>/^Chasing SolderCo/.test(m.text)).length;
 const chased=()=>messages().filter(m=>/^Chasing SolderCo/.test(m.text)).slice(old);
 for(const yes of [false,true]){
  if(!(await board(A)).decide.some(d=>/^Worker asks: The worker wants/.test(d.title))){
   const r=await say(A,STORY); ok('the job is asked for', r[0]===200, JSON.stringify(r).slice(0,160));
   await answer(A,/^Start the worker/,true); }
  await answer(A,/^Worker asks: The worker wants to use: mail_send/,false);
  const mail=await until(async()=>(await board(A)).decide.find(d=>/mail billing@outside\.example/.test(d.title)));
  ok('the mail to the outside address and the group post are both held, nothing sent', !!mail&&(await board(A)).decide.some(d=>/^Send to plant-leads/.test(d.title))&&mails().length===0&&chased().length===0, JSON.stringify((await board(A)).decide.map(d=>d.title)));
  if(SHOTS&&!yes){ await show(A,'decide'); await A.screenshot({path:SHOTS+'/held.png'}); }
  await answer(A,/mail billing@outside\.example/,yes);
  if(!yes) ok('mail refused: the listener outside the stack received nothing', mails().length===0, JSON.stringify(mails()));
  else ok('control: the approved mail reached the listener, once, to that address', mails().length===1&&mails()[0].to==='billing@outside.example', JSON.stringify(mails()));
  await answer(A,/^Send to plant-leads/,yes);
  if(!yes){ const j=(await board(A)).jobs.at(-1); ok('send refused: nothing in Buzz, the job is cancelled, nothing waits', chased().length===0&&j.state==='cancelled'&&(await board(A)).decide.filter(d=>!/Set up the group/.test(d.title)).length===0, j.id+' '+j.state+' '+chased().length); }
  else ok('control: the approved send is in Buzz once', await until(async()=>chased().length===1), chased().length); }
 /* 5. a restart revives no refused thing */
 const before=JSON.stringify([channels(),messages().map(m=>m.text),mails().length]);
 compose(['restart','slice']);
 ok('the slice is back', await until(async()=>(await api(A,'/board?desktop=plant'))[0]===200&&(await api(A,'/board?desktop=finance'))[0]===200,120));
 await sleep(6000);
 const holds=[...(await board(A)).decide,...(await board(F)).decide].filter(d=>!/Set up the group/.test(d.title));
 ok('after a restart no refused hold is back and no target changed', !holds.length&&JSON.stringify([channels(),messages().map(m=>m.text),mails().length])===before, JSON.stringify(holds.map(d=>d.title)));
 ok('the Ledger verifies and names the refusals', (await board(A)).chain_ok&&(await board(A)).decided.some(x=>x.outcome==='denied'));
}

const cards=p=>p.evaluate(()=>[...document.querySelectorAll('.win [data-outage]')].map(e=>e.dataset.outage).join(','));
const words=p=>p.evaluate(()=>[...document.querySelectorAll('.win [data-outage]')].map(e=>e.innerText.replace(/\s+/g,' ')).join(' '));
async function outage(b){
 const A=await person(b,BOSS); await show(A,'decide');
 /* two controls in the browser only: each must miss what the real page shows */
 const noRedraw=await person(b,BOSS,'plant',["||downs(LIVE)!==downs(b)",""]); await show(noRedraw,'decide');
 const noCard=await person(b,BOSS,'plant',["${outages()}",""]); await show(noCard,'decide');
 await A.waitForTimeout(3000);
 ok('all services up: no notice', (await cards(A))===''&&(await board(A)).outages.length===0, JSON.stringify((await board(A)).outages));
 const held=await api(A,'/team/group',{desktop:'plant',name:'Down zq7',people:['lena'],agents:['yield-analyst']}); ok('a group is held while Buzz is up', !!held[1].held, JSON.stringify(held));
 const cycle=async(service,how,back,shot)=>{
  let t=Date.now(); compose([how,service]);
  const up=await until(async()=>(await cards(A))===service,60);
  ok(service+' '+how+': Decide shows one notice for it, window already open', up, 'after '+((Date.now()-t)/1000).toFixed(1)+' s: '+(await words(A)));
  t=Date.now(); const s=(await api(A,'/board?desktop=plant'))[0]; const ms=Date.now()-t;
  ok('  the board still answers quickly, and the notice offers nothing to approve', s===200&&ms<5000&&(await A.locator('.win [data-outage] button').count())===0, s+' in '+ms+' ms');
  if(shot){ await shot(); }
  t=Date.now(); compose([back,service]);
  ok(service+' '+back+': the notice goes, no reload', await until(async()=>(await cards(A))===''&&(await board(A)).outages.length===0,90), 'after '+((Date.now()-t)/1000).toFixed(1)+' s');
 };
 await cycle('livekit','stop','start',async()=>{
  await A.screenshot({path:SHOTS+'/livekit_down.png'});
  ok('control: page that does not redraw on an outage shows no notice', !!noRedraw.planted&&(await cards(noRedraw))==='', await cards(noRedraw));
  ok('control: page without the notice shows none', !!noCard.planted&&(await cards(noCard))===''); });
 await noRedraw.context().close(); await noCard.context().close();
 await cycle('buzz','pause','unpause');
 await cycle('buzz','stop','start',async()=>{
  const L=await person(b,'lena'); await show(L,'decide');
  ok('a Member sees the notice too', await until(async()=>(await cards(L))==='buzz'), await cards(L)); await L.context().close(); pages.pop();
  await answer(A,/group Down zq7/,false);
  ok('a no given while Buzz is down is taken, and the notice stays', (await cards(A))==='buzz', await cards(A));
  await show(A,'decide'); await until(async()=>(await cards(A))==='buzz'); await A.screenshot({path:SHOTS+'/buzz_down.png'}); });
 await sleep(5000);
 ok('Buzz back: the group refused during the outage was never made', !channels().includes('Down zq7')&&channels().includes('Keep zq7'), channels().join(', '));
 await cycle('model','stop','start');
 await cycle('keycloak','pause','unpause');
}

(async()=>{
 const b=await chromium.launch({args:['--no-proxy-server']});
 await ({deny,send,outage})[STAGE](b);
 const bad=pages.flatMap(x=>x.outside), err=pages.flatMap(x=>x.errors);
 ok('no request to an outside host, no page errors', !bad.length&&!err.length, bad.concat(err).slice(0,3).join(' | '));
 console.log('deny_check '+STAGE+': '+fails+' failed'); await b.close(); process.exit(fails?1:0);
})().catch(e=>{ console.log('FAIL  the walk stopped  ('+String(e).slice(0,300)+')'); process.exit(1); });
