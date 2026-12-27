// node outage_browser.js <slice-ip>   env: PROJECT, ENVFILE, PW, SHOTS, BASE_BRIDGE (optional: an older bridge.js)
// The slice service is killed, then paused, under open Work, Decide, and Ledger windows, then brought back.
// "Red" below means the rule named. Plants rewrite the served page in one browser tab only.
const {chromium}=require('playwright'), net=require('net'), fs=require('fs'), {execFile}=require('child_process');
let ip=process.argv[2]; const {PROJECT,ENVFILE,PW,SHOTS,BASE_BRIDGE}=process.env, BOSS=process.env.BOSS||'ada', USED=!!process.env.USED;
// USED: an earlier stage worked on this desktop, so its open holds are refused first and jobs are counted from there
const PORT=19100+(process.pid%700), url='http://127.0.0.1:'+PORT;
net.createServer(c=>{ const u=net.connect(8765,ip); c.pipe(u).pipe(c); c.on('error',()=>u.destroy()); u.on('error',()=>c.destroy()); }).listen(PORT).unref();
const sh=(cmd,args)=>new Promise((res,rej)=>execFile(cmd,args,(e,o,er)=>e?rej(new Error(er)):res(o.trim())));
const dc=(...a)=>sh('docker',['compose','-p',PROJECT,'-f',__dirname+'/compose.yaml','--env-file',ENVFILE,...a]);
const sleep=ms=>new Promise(r=>setTimeout(r,ms)), T0=Date.now(), at=()=>((Date.now()-T0)/1000).toFixed(0)+' s';
let fails=0; const ok=(n,c,x='')=>{ if(!c) fails++; console.log((c?'PASS':'FAIL')+'  '+n+(x!==''?'  ('+String(x).slice(0,260)+')':'')); };
const STORY='Chase the delayed shipment in line3_shipment.json with SolderCo and tell Plant leads', MARK='zq7mark';
const SAMPLE=/WO-24\d\d|Fabline|Line 3 yield|oven zone|Friday board brief|Solder paste, supplier|Spend ledger/i;
const errors=[];
// counts the board reads that failed, and how many had failed when the first notice appeared
const PROBE=()=>{ const f=window.fetch; window.__p={fails:0,atNotice:null};
 window.fetch=(u,o)=>{ const r=f(u,o); if(String(u).startsWith('/board?after=')) r.then(x=>{ if(!x.ok) __p.fails++; },()=>{ __p.fails++; }); return r; };
 new MutationObserver(()=>{ if(__p.atNotice===null&&document.querySelector('.win [data-unavailable]')) __p.atNotice=__p.fails; }).observe(document,{subtree:true,childList:true}); };
async function page(b,user,apps,swap){
 const c=await b.newContext({viewport:{width:1440,height:900},reducedMotion:'reduce'}); const p=await c.newPage(); p.setDefaultTimeout(60000);
 p.on('pageerror',e=>errors.push((swap?'plant ':'')+String(e).slice(0,160)));
 await p.addInitScript(PROBE);
 if(swap) await p.route(url+'/?noboot',async rt=>{ const r=await rt.fetch(); const t=await r.text(); const out=swap(t); p.planted=out!==t; await rt.fulfill({response:r,body:out}); });
 await p.goto(url+'/?noboot'); await p.fill('[name=username]',user); await p.fill('[name=password]',PW);
 await Promise.all([p.waitForNavigation(),p.click('button')]);
 await p.goto(url+'/?noboot'+(user===BOSS?'&desktop=plant':'')); await p.waitForFunction(()=>window.SLICE); await p.click('#enter');
 if(apps.length&&user!==BOSS) await p.waitForFunction(()=>SLICE.card('J1'),null,{timeout:90000});   // first read done, events played
 await p.waitForTimeout(2500);
 for(const a of apps) await p.evaluate(a=>{ const b=document.createElement('button'); b.dataset.liveOpen=a; document.body.appendChild(b); b.click(); b.remove(); },a);
 return p; }
const board=p=>p.evaluate(()=>fetch('/board').then(r=>r.json()));
const api=(p,path,body)=>p.evaluate(async([u,b])=>(await fetch(u,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)})).status,[path,body]);
const until=async(fn,secs=60)=>{ const t=Date.now(); for(;;){ const v=await fn().catch(()=>false); if(v||Date.now()-t>secs*1000) return v; await sleep(400); } };
/* What the tab holds now: notices, server cards in windows, the mockup's own lists, and marked text. */
const look=(p,marks)=>p.evaluate(([marks,sample])=>{ const wins=[...document.querySelectorAll('.win')], text=wins.map(w=>w.innerText).join(' ').replace(/\s+/g,' ');
 const all=document.body.cloneNode(true); const live=[...document.body.querySelectorAll('.toast')].map(t=>t.innerText);
 let page=document.body.innerText; for(const t of live) page=page.split(t).join(''); const badge=document.querySelector('#dock .badge');
 const widgets=[...document.querySelectorAll('#widgets .wg')].map(w=>w.innerText).join(' '), claim=(page+' '+widgets+' '+document.querySelector('#greetN').textContent).match(/Nothing waits on you|Nothing needs you|open orders:|All quiet/);
 return {claim:claim?claim[0]:'', greet:document.querySelector('#greetN').textContent, said:document.querySelectorAll('[data-unavailable-widget]').length,
  live:wins.flatMap(w=>[...w.querySelectorAll('[data-live]')].map(e=>e.dataset.live)),
  notices:wins.filter(w=>w.querySelector('[data-unavailable]')).length, wins:wins.length,
  label:wins.map(w=>(w.querySelector('[data-unavailable]')||{}).innerText||'').filter(Boolean).join(' | '),
  cards:wins.reduce((n,w)=>n+w.querySelectorAll('[data-wo],[data-entry],[data-slice],[data-slice-ok],[data-slice-no],[data-head]').length,0),
  stale:marks.filter(m=>text.includes(m)), sample:(text.match(new RegExp(sample,'i'))||[''])[0],
  list:(badge&&!badge.classList.contains('gone')?'badge '+badge.textContent:'')+marks.filter(m=>page.replace(/\s+/g,' ').includes(m)&&!text.includes(m)).join(',')}; },[marks,SAMPLE.source]);
const broken=s=>[s.notices!==s.wins||!s.wins?'no notice':'', s.cards||s.stale.length?'stale card':'', s.list?'mockup list':'', s.claim?'claims nothing waits':'', s.sample?'sample':''].filter(Boolean);

// types a question in the command bar; true when a notice about the outage appears
const told=async(p,tag)=>{ await p.evaluate(()=>document.querySelectorAll('.toast').forEach(t=>t.remove())); await p.keyboard.press('Control+k'); await p.fill('#cmdIn','is anyone there '+tag); await p.press('#cmdIn','Enter');
 return until(async()=>(await p.locator('.toast').allInnerTexts()).join(' ').includes('AURORA is unavailable'),15); };

(async()=>{
 const b=await chromium.launch({args:['--no-proxy-server','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
 const ada=await page(b,BOSS,['decide']);
 if(USED){ const open=()=>ada.evaluate(()=>fetch('/board?desktop=plant').then(r=>r.json()).then(x=>x.decide.map(d=>d.id)));
  for(const id of await open()) await api(ada,'/decide',{id,decision:'deny',desktop:'plant'}); ok('used desktop: the Owner refuses every open hold before the outage', !(await open()).length); }
 else { await until(async()=>(await board(ada)).decide.length===1); const g=(await board(ada)).decide[0]; if(g) await api(ada,'/decide',{id:g.id,decision:'approve',desktop:'plant'}); }
 await ada.context().close();
 const seed=await page(b,'lena',[]);
 const had=(await board(seed)).jobs.length;
 await api(seed,'/say',{text:STORY}); await until(async()=>(await board(seed)).decide.length===1);
 const first=(await board(seed)).decide[0].id; await api(seed,'/decide',{id:first,decision:'approve'});
 await until(async()=>{ const d=(await board(seed)).decide; return d.length===1&&d[0].id!==first; });
 await api(seed,'/say',{text:'What is slipping today? '+MARK}); await until(async()=>(await board(seed)).jobs.some(j=>j.text.includes(MARK)&&j.state==='done'));
 let s=await board(seed); ok('seeded: two jobs, one open hold, one decided, a signed record', s.jobs.length===had+2&&s.decide.length===1&&s.decided.length>0&&s.chain_ok, [s.jobs.length,s.decide.length,s.decided.length,s.total,at()].join(' '));
 const marks=[MARK,STORY.slice(0,30),s.decide[0].title,s.head.slice(0,16),'Nothing waits on you','Every signature verifies'];
 const base=BASE_BRIDGE&&fs.readFileSync(BASE_BRIDGE,'utf8');
 const PLANTS={
  'E0130 bridge (the leading build as it is)':base&&{rule:'stale card',red:['kill','pause','503'],swap:t=>{ const i=t.indexOf('/* The served interface.'), j=t.indexOf('/* Settings window:'); return i<0||j<i?t:t.slice(0,i)+base+t.slice(j); }},
  'keeps the old data':{rule:'stale card',red:['kill','pause','503'],swap:t=>t.replace('if(NAIVE) return; LIVE=null;','if(NAIVE) return;')},
  'mockup lists not emptied':{rule:'mockup list',red:['kill','pause','503'],swap:t=>t.replace('WORK.splice(0,WORK.length); st.pending.splice(0,st.pending.length); st.decided.splice(0,st.decided.length);\n  draw(); }','draw(); }')},
  'status line left on':{rule:'claims nothing waits',red:['kill','pause','503'],   // two guards hide it: the bridge and the paint law
    swap:t=>t.replace("bar.style.display=LIVE?'':'none';",'').replace('#cbar > :not([data-live="status"]), ','')},
  'no read timeout':{rule:'no notice',red:['pause'],skip:['kill'],swap:t=>t.replace('{signal:AbortSignal.timeout(READ_MS)}','{}')},
  'sends into a silent service':{rule:'silent ask',red:['pause'],ask:true,swap:t=>t.replace('const post=(path,body)=>DOWN?Promise.resolve(notSent()):','const post=(path,body)=>')}};
 const APPS=['work','decide','ledger'], clean={}; for(const a of APPS) clean[a]=await page(b,'lena',[a]);
 const plants={}; for(const [n,v] of Object.entries(PLANTS)) if(v) plants[n]=Object.assign(await page(b,'lena',['decide','ledger'],v.swap),{spec:v});
 for(const a of APPS){ await until(async()=>(await look(clean[a],marks)).cards>0); const x=await look(clean[a],marks);
  ok('healthy '+a+': the same check sees server data (it is not blind)', x.notices===0&&x.cards>0&&x.stale.length>0&&x.live.includes(a), JSON.stringify([x.cards,x.stale.length,x.list])); }
 for(const [n,p] of Object.entries(plants)){ await until(async()=>(await look(p,marks)).cards>0); ok('plant in place: '+n, !!p.planted); }
 const reset=p=>p.evaluate(()=>{ __p.fails=0; __p.atNotice=null; });
 const MODES={kill:[()=>dc('kill','slice'),()=>dc('start','slice')], pause:[()=>dc('pause','slice'),()=>dc('unpause','slice')],
  '503':[async()=>{ for(const p of [...Object.values(clean),...Object.values(plants)]) await p.route('**/board?*',r=>r.fulfill({status:503,contentType:'application/json',body:'{"error":"mock"}'})); },
         async()=>{ for(const p of [...Object.values(clean),...Object.values(plants)]) await p.unroute('**/board?*'); }]};
 for(const [mode,[down,up]] of Object.entries(MODES).filter(([m])=>(process.env.MODES||'kill pause 503').split(' ').includes(m))){
  console.log('## '+mode+(mode==='503'?' (answer injected in the browser, not the service)':'')+' at '+at());
  for(const p of [...Object.values(clean),...Object.values(plants)]) await reset(p);
  await down(); const t=Date.now();
  const seen=await Promise.all(APPS.map(async a=>{ const got=await until(async()=>(await look(clean[a],marks)).notices>0,60); return [a,got,((Date.now()-t)/1000).toFixed(1),await clean[a].evaluate(()=>__p.atNotice)]; }));
  for(const [a,got,secs,n] of seen) ok(mode+' '+a+': notice after the first lost read', got&&n===1, secs+' s after the stop command returned, failed reads at notice: '+n);
  await sleep(12000);                    // the mockup's timers and the next reads run while the service is away
  for(const a of APPS){ const x=await look(clean[a],marks); ok(mode+' '+a+': labelled, no card, no old or sample text, lists empty', !broken(x).length&&x.label.includes('is unavailable')&&x.greet==='AURORA is unavailable', broken(x).join()+' '+x.label+' '+JSON.stringify([x.live,x.cards,x.stale,x.list,x.claim,x.greet,x.said])); if(SHOTS&&mode==='kill') await clean[a].screenshot({path:SHOTS+'/down_'+a+'.png'}); }
  for(const [n,p] of Object.entries(plants)){ if(p.spec.ask||(p.spec.skip||[]).includes(mode)) continue; /* skip: under kill the connection may fail at once or hang */ const x=await look(p,marks), r=broken(x), want=p.spec.red.includes(mode);
   ok(mode+' plant "'+n+'" '+(want?'goes red on '+p.spec.rule:'stays green (control)'), want?r.includes(p.spec.rule):!r.length, 'red: '+(r.join()||'none')+' '+JSON.stringify([x.cards,x.list]));
   if(SHOTS&&mode==='kill'&&n.startsWith('E0130')) await p.screenshot({path:SHOTS+'/base_kill.png'}); }
  if(mode!=='503'){
   ok(mode+': a question typed now is answered with a notice, not silence', await told(clean.work,mode));
   // judged on pause only: a send to a killed container may fail at once or hang, so it is no control there
   if(mode==='pause') ok('pause plant "sends into a silent service" goes red on silent ask', !await told(plants['sends into a silent service'],'planted')); }
  const u=Date.now(); await up();
  await until(async()=>(await board(seed)).head,150); s=await board(seed);
  const same=async a=>{ const x=await clean[a].evaluate(()=>({n:document.querySelectorAll('.win [data-unavailable]').length,wo:[...document.querySelectorAll('.win [data-live="work"] [data-wo]')].map(e=>e.dataset.wo).sort().join(),
     d:[...document.querySelectorAll('.win [data-live="decide"] [data-slice]')].map(e=>e.dataset.slice).sort().join(),h:(document.querySelector('.win [data-head]')||{}).textContent||''})); const s=await board(seed);
    return !x.n&&(a==='work'?x.wo===s.jobs.map(j=>j.id).sort().join()&&!!x.wo:a==='decide'?x.d===s.decide.map(d=>d.id).sort().join()&&!!x.d:x.h===s.head.slice(0,16)); };
  for(const a of APPS) ok(mode+' '+a+': recovers with no reload to what the server holds', await until(()=>same(a),90), ((Date.now()-u)/1000).toFixed(1)+' s after the start command began');
  // a change made after recovery must reach all three open windows
  await api(seed,'/say',{text:'Is line two on time after '+mode+'? '+MARK}); await until(async()=>(await board(seed)).jobs.some(j=>j.text.includes('after '+mode)&&j.state==='done'));
  for(const a of APPS) ok(mode+' '+a+': shows a change made after recovery', await until(()=>same(a))&&(await board(seed)).jobs.filter(j=>j.text.includes('after '+mode+'?')).length===1);
  s=await board(seed); marks[3]=s.head.slice(0,16);
 }
 ok('no question typed while unavailable became a job on the clean tab', !(await board(seed)).jobs.some(j=>/is anyone there (kill|pause)$/.test(j.text)));
 ok('no page errors on the clean tabs', !errors.filter(e=>!e.startsWith('plant ')).length, errors.join(' | '));
 console.log('outage_browser: '+fails+' failed, '+at()); await b.close(); process.exit(fails?1:0);
})().catch(e=>{ console.log('FAIL  the run did not finish: '+e.message.slice(0,500)); process.exit(1); });
