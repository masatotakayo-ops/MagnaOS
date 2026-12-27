// Chromium against the RUNNING stack: Ask, Work, Decide, and Ledger through the served sign-in page.
// node screens_check.js <slice container address> <password> [picture folder]   (Linux)
const {chromium}=require('playwright'), net=require('net');
const [ip,PW,SHOTS]=process.argv.slice(2); let BASE, HOST;   // a free loopback port, so two checks never collide
const fwd=net.createServer(c=>{ const u=net.connect(8765,ip); c.pipe(u).pipe(c); c.on('error',()=>u.destroy()); u.on('error',()=>c.destroy()); });
let fails=0; const ok=(n,c,x='')=>{ if(!c) fails++; console.log((c?'PASS':'FAIL')+'  '+n+(x?'  ('+String(x).slice(0,300)+')':'')); };
const SAMPLE=/WO-\d{4}|Line 3 yield recovery|oven zone|Shift handover|Yield drop response|supplier scan|Board brief|\bMei\b/;
const REQ='Chase the delayed shipment in line3_shipment.json with SolderCo and tell Plant leads';
const errors=[], outside=[];
(async()=>{
 await new Promise(r=>fwd.listen(0,'127.0.0.1',r)); HOST='127.0.0.1:'+fwd.address().port; BASE='http://'+HOST;
 const b=await chromium.launch({args:['--no-proxy-server']});
 async function signIn(user){
  const pg=await (await b.newContext({viewport:{width:1440,height:900}})).newPage();
  pg.on('console',m=>{ if(m.type()==='error'&&!/status of 40[139]/.test(m.text())) errors.push(user+': '+m.text().slice(0,200)); });
  pg.on('pageerror',e=>errors.push(user+': '+String(e).slice(0,200)));
  pg.on('request',r=>{ const u=r.url(); if(!u.startsWith('data:')&&!u.startsWith('blob:')&&new URL(u).host!==HOST) outside.push(u); });
  await pg.goto(BASE+'/'); await pg.fill('[name=username]',user); await pg.fill('[name=password]',PW);
  await Promise.all([pg.waitForNavigation(), pg.click('button')]);
  if(user==='ada') await pg.goto(BASE+'/?desktop=plant');     // her first group is finance
  await pg.waitForFunction(()=>window.SLICE,null,{timeout:30000}); await pg.click('#enter'); await pg.waitForTimeout(3000);
  return pg; }
 const state=pg=>pg.evaluate(()=>fetch('/state'+location.search).then(r=>r.json()));
 const win=(pg,id)=>pg.evaluate(id=>{ const w=document.querySelector('.win[data-id="'+id+'"] .wc'); return w?w.innerText.replace(/\s+/g,' '):''; },id);
 const command=async(pg,t)=>{ await pg.keyboard.press('Control+k'); await pg.fill('#cmdIn',t); await pg.press('#cmdIn','Enter'); };
 const until=async(pg,f,what,ms=45000)=>{ const end=Date.now()+ms; let s; while(Date.now()<end){ s=await state(pg); if(f(s)) return s; await pg.waitForTimeout(500); } throw new Error('never: '+what+' '+JSON.stringify(s&&{jobs:s.jobs,open:s.open})); };
 const openWin=async(pg,id)=>{ await command(pg,''); await pg.keyboard.press('Escape'); await pg.evaluate(id=>{ const d=document.createElement('button'); d.dataset.open=id; document.body.appendChild(d); d.click(); d.remove(); },id); await pg.waitForTimeout(1200); };
 const shot=(pg,n)=>SHOTS?pg.screenshot({path:SHOTS+'/'+n+'.png'}):null;

 // an admin approves the desktop's group first, on the Decide screen
 const ada=await signIn('ada'); await openWin(ada,'decide');
 let s=await state(ada); ok('admin Decide shows the held group set-up from the server', s.open.length===1 && (await ada.locator('[data-slice-ok="'+s.open[0]+'"]').count())===1, JSON.stringify(s.open));
 await ada.click('[data-slice-ok="'+s.open[0]+'"]'); s=await until(ada,t=>!t.open.length,'group approved');
 await ada.context().close();

 const pg=await signIn('lena');
 await pg.waitForTimeout(1000);
 for(const id of ['work','decide','ledger']){ await openWin(pg,id); const t=await win(pg,id); ok(id+' screen opens with no sample data', t && !SAMPLE.test(t) && (id!=='ledger'||t.includes('Spend and Work Ledger')), SAMPLE.exec(t)||t.slice(0,120)); }
 // Ask
 await pg.fill('#askIn','What is slipping on line 3?'); await pg.press('#askIn','Enter');
 s=await until(pg,t=>Object.values(t.answers||{}).some(a=>a.state==='done'),'answer');
 const [ans,a]=Object.entries(s.answers).find(([,a])=>a.state==='done'); await pg.waitForTimeout(3500);
 ok('Ask: the model answer is on screen', (await win(pg,'ask')).includes(a.answer.slice(0,40)), a.answer);
 await shot(pg,'ask');
 await openWin(pg,'work'); await pg.click('.win[data-id="work"] [data-wo="'+ans+'"]'); await pg.waitForTimeout(800);
 let w=await win(pg,'work');
 ok('Work: the Ask job shows done with its Ledger entries', w.includes(ans) && w.includes('answered') && w.includes('verify.pass') && (await pg.locator('[data-col="done"] [data-wo="'+ans+'"]').count())===1, w.slice(0,200));
 // a held job stays held on screen for as long as the server holds it
 await command(pg,REQ); s=await until(pg,t=>t.open.length===1,'job held'); const jid=s.job.id;
 await pg.waitForTimeout(65000); s=await state(pg); await openWin(pg,'work');
 const col=await pg.evaluate(id=>{ const c=document.querySelector('.win[data-id="work"] [data-wo="'+id+'"]'); return c&&c.closest('[data-col]').dataset.col; },jid);
 ok('65 s later the queued job is not shown as done', s.jobs[jid]==='queued' && col==='waiting', 'server '+s.jobs[jid]+', page column '+col);
 await shot(pg,'work');
 // decide on the Decide screen until the job ends
 let n=0; const titles=[]; for(;n<8;n++){ s=await state(pg); if(s.jobs[jid]==='done') break; if(!s.open.length){ await pg.waitForTimeout(1500); continue; } const i=s.open[0]; titles.push(s.decide[i].title); await openWin(pg,'decide');
   await pg.click('[data-slice-ok="'+i+'"]'); await until(pg,t=>!t.open.includes(i),'decided '+i); await pg.waitForTimeout(1500); }
 s=await until(pg,t=>t.jobs[jid]==='done','story job done '+titles.join(' | ')); await pg.waitForTimeout(3500); await openWin(pg,'work');
 ok('Work: done only after the server says done', (await pg.locator('[data-col="done"] [data-wo="'+jid+'"]').count())===1, titles.length+' decisions, server done: '+titles.join(' | '));
 await openWin(pg,'decide'); let d=await win(pg,'decide');
 ok('Decide: nothing waits, and every decision is listed with who decided', d.includes('Nothing waiting') && (await pg.locator('[data-decided]').count())>=titles.length && d.includes('lena'), d.slice(0,200));
 await openWin(pg,'ledger'); const l=await win(pg,'ledger'); s=await state(pg);
 const seqs=await pg.locator('[data-workledger] [data-entry]').count();
 ok('Ledger: as many entries as the server has, and it verifies', seqs===s.events.length && l.includes('Every signature verifies') && !SAMPLE.test(l), seqs+' on screen, '+s.events.length+' served');
 await shot(pg,'ledger');
 // a reload keeps what the server holds
 await pg.reload(); await pg.waitForFunction(()=>window.SLICE); await pg.click('#enter'); await pg.waitForTimeout(3000); await openWin(pg,'work');
 ok('after a reload the jobs are still shown', (await pg.locator('[data-wo="'+jid+'"]').count())>0 && (await pg.locator('[data-wo="'+ans+'"]').count())>0);
 const faces=await pg.evaluate(async()=>{ await document.fonts.ready; return [...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family.replace(/["']/g,'')+' '+f.weight); });
 ok('brand: only Inter 500, Inter 600, and DM Mono load', faces.length>0 && faces.every(f=>/^(Inter (500|600)|DM Mono 400)$/.test(f)), [...new Set(faces)].join(', '));
 ok('brand: these screens have no em dash', ![await win(pg,'work'), d, l].some(t=>t.includes('\u2014')));
 ok('no console errors', !errors.length, errors.slice(0,4).join(' | '));
 ok('no request to any outside host', !outside.length, outside.slice(0,3).join(' '));
 console.log('screens checks failed: '+fails); await b.close(); process.exit(fails?1:0);
})().catch(e=>{ console.log('FAIL  '+String(e).slice(0,600)); process.exit(2); });
