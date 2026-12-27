// node screens_check.js <url> <password>: a person signs in on the served page and uses Work, Decide, and Ledger.
// Every claim is compared with GET /board from the same browser. Three plants break the page in the browser only;
// each must turn a check red. Prints PASS or FAIL per line, then the count of failures.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const [url,PW,SHOTS]=process.argv.slice(2);
const STORY='Chase the delayed shipment in line3_shipment.json with SolderCo and tell Plant leads';
const ADMIN=process.env.ADMIN||'ada';   // who says yes to the desktop's group: omar after the wizard
const MARK='zq7mark', Q='What is slipping today? '+MARK;
const SAMPLE=/WO-24\d\d|Fabline|Line 3 yield|oven zone|Friday board brief|Solder paste, supplier|Spend ledger/i;
let fails=0; const ok=(n,c,x='')=>{ if(!c) fails++; console.log((c?'PASS':'FAIL')+'  '+n+(x?'  ('+String(x).slice(0,300)+')':'')); };

async function page(b,plant,user='lena'){
 const c=await b.newContext({viewport:{width:1440,height:900}}); const p=await c.newPage(); const errors=[], outside=[];
 p.on('pageerror',e=>errors.push(String(e))); p.on('console',m=>{ if(m.type()==='error') errors.push(m.text()+' '+(m.location().url||'')); });
 p.on('request',r=>{ const u=r.url(); if(!u.startsWith(url)&&!/^(data|blob):/.test(u)) outside.push(u); });
 if(plant) await p.route(url+'/?noboot',async rt=>{ const r=await rt.fetch(); let t=await r.text(); if(!t.includes(plant[0])){ await rt.fulfill({response:r,body:t}); return; }
   p.planted=true; await rt.fulfill({response:r,body:t.replace(plant[0],plant[1])}); });
 await p.goto(url+'/?noboot'); await p.fill('[name=username]',user); await p.fill('[name=password]',PW);
 errors.length=0; await Promise.all([p.waitForNavigation(),p.click('button')]);
 await p.goto(url+'/?noboot'+(user===ADMIN?'&desktop=plant':'')); await p.waitForFunction(()=>window.SLICE); await p.click('#enter'); await p.waitForTimeout(1800);
 return {c,p,errors,outside};
}
const say=async(p,t)=>{ await p.keyboard.press('Control+k'); await p.fill('#cmdIn',t); await p.press('#cmdIn','Enter'); };
const board=p=>p.evaluate(()=>{ const d=new URLSearchParams(location.search).get('desktop'); return fetch('/board'+(d?'?desktop='+d:'')).then(r=>r.json()); });
const show=async(p,app)=>{ await p.evaluate(a=>{ document.querySelectorAll('.win [data-close]').forEach(b=>b.click()); },app); await p.waitForTimeout(600);
 await p.keyboard.press('Escape'); await p.evaluate(a=>{ const b=document.createElement('button'); b.dataset.liveOpen=a; document.body.appendChild(b); b.click(); b.remove(); },app); await p.waitForTimeout(900); };
const text=(p,app)=>p.evaluate(a=>{ const e=document.querySelector(`.win [data-live="${a}"]`); return e?e.innerText.replace(/\s+/g,' '):''; },app);
const column=(p,id)=>p.evaluate(i=>{ const e=document.querySelector(`.win [data-live="work"] [data-wo="${i}"]`); return e?e.closest('[data-col]').dataset.col:null; },id);
/* Waits for what should happen instead of a fixed time: a loaded machine is slow, not wrong. */
const until=async(p,fn,secs=40)=>{ const t=Date.now(); for(;;){ const v=await fn().catch(()=>false); if(v||Date.now()-t>secs*1000) return v; await p.waitForTimeout(700); } };
const sample=async p=>{ const found=[]; for(const a of ['work','decide','ledger']){ await show(p,a); const t=await text(p,a); const m=t.match(SAMPLE); if(!t) found.push(a+': no live screen'); else if(m) found.push(a+': '+m[0]); }
 return found; };

(async()=>{
 const b=await chromium.launch({args:['--no-proxy-server']});
 const ada=await page(b,null,ADMIN); await ada.p.waitForTimeout(4000); await show(ada.p,'decide');
 let g=(await board(ada.p)).decide;          // the Buzz group of this desktop: an admin says yes in Decide, once
 ok('an admin sees the group set-up in Decide', g.length===1&&!g[0].job&&(await ada.p.locator(`.win [data-slice="${g[0].id}"]`).count())===1, JSON.stringify(g.map(d=>d.title)));
 if(g[0]) await ada.p.click(`.win [data-slice-ok="${g[0].id}"]`); await ada.p.waitForTimeout(4000);
 ok('the admin yes empties Decide, no errors on that page', (await board(ada.p)).decide.length===0&&!ada.errors.length, ada.errors.slice(0,3).join(' | ')); await ada.c.close();
 let {p,errors,outside}=await page(b);
 ok('empty stack: the three screens hold no sample data', !(await sample(p)).length, (await sample(p)).join(' | '));
 await say(p,STORY); await until(p,async()=>(await board(p)).decide.length===1);
 let s=await board(p); const jid=s.jobs.length&&s.jobs[s.jobs.length-1].id;
 ok('Ask by command bar makes a queued job with one hold', !!jid&&s.jobs.at(-1).state==='queued'&&s.decide.length===1, JSON.stringify([s.jobs.at(-1)?.state,s.decide.length]));
 await p.waitForTimeout(45000);                  // the mockup's own timers marked such a job Done (E0119)
 await show(p,'work'); const col=await column(p,jid), t=await text(p,'work');
 ok('after 45 s a queued job is shown waiting, not Done', col==='waiting'&&(await board(p)).jobs.at(-1).state==='queued', col+' '+t.slice(0,160));
 const count=await p.evaluate(()=>document.querySelector('.win .au-n.hot')?.textContent);
 ok('after 45 s the Decide count is the server count, no sample decision added', count===String((await board(p)).decide.length), count);
 if(SHOTS) await p.screenshot({path:SHOTS+'/work_waiting.png'});
 // plants: the page is broken in the browser; the check that guards that line must go red. Run here, while the
 // server holds one queued job and one hold, and each judged only after the planted page has loaded the job.
 const loaded=async q=>{ await show(q,'work'); return until(q,async()=>(await column(q,jid))!==null); };
 const PLANTS=[
  ['sample spend screen left in place',"body:ledgerBody,mount:null","mount:null",async q=>(await loaded(q))&&(await sample(q)).length>0],
  ['Decide not loaded from the server',"const D=LIVE?LIVE.decide:[];","const D=[];",async q=>{ if(!await loaded(q)) return false; await show(q,'decide'); return (await board(q)).decide.length===1&&(await q.locator('.win [data-slice]').count())===0; }],
  ['a queued job painted Done',"const columnOf=j=>","const columnOf=j=>j.state==='queued'?'done':",async q=>(await loaded(q))&&(await column(q,jid))==='done'&&(await board(q)).jobs.find(j=>j.id===jid).state==='queued'],
  ['the mockup sample decision let in',"st.pending.push=function(){ return this.length; };","",async q=>{ if(!await loaded(q)) return false; await q.waitForTimeout(47000); await show(q,'work'); return (await q.evaluate(()=>document.querySelector('.win .au-n.hot')?.textContent))!==String((await board(q)).decide.length); }]];
 for(const [name,from,to,red] of PLANTS){ const x=await page(b,[from,to]); ok('plant caught: '+name, !!x.p.planted&&await red(x.p), x.p.planted?'':'line not found'); await x.c.close(); }
 await p.reload(); await p.waitForFunction(()=>window.SLICE); await p.click('#enter'); await p.waitForTimeout(1500);
 await show(p,'decide'); await until(p,async()=>(await p.locator('.win [data-slice]').count())===1); s=await board(p);
 ok('after a reload Decide shows the hold the server holds', s.decide.length===1&&(await p.locator(`.win [data-slice="${s.decide[0].id}"]`).count())===1&&(await text(p,'decide')).includes(s.decide[0].title.slice(0,30)), s.decide[0]?.id);
 let was=s.decide[0].id; await p.click(`.win [data-slice-ok="${was}"]`);
 await until(p,async()=>{ const d=(await board(p)).decide; return d.length===1&&d[0].id!==was; });
 s=await board(p); await show(p,'decide'); await until(p,async()=>(await p.locator(`.win [data-slice="${s.decide[0].id}"]`).count())===1);
 ok('approving the start brings the send to Decide', s.decide.length===1&&(await p.locator(`.win [data-slice="${s.decide[0].id}"]`).count())===1, JSON.stringify(s.decide.map(d=>d.title)));
 if(SHOTS) await p.screenshot({path:SHOTS+'/decide.png'});
 await p.click(`.win [data-slice-ok="${s.decide[0].id}"]`);
 await show(p,'work'); await until(p,async()=>(await column(p,jid))==='done'); s=await board(p);
 ok('approving the send ends the job: server done, screen Done', s.jobs.find(j=>j.id===jid).state==='done'&&(await column(p,jid))==='done', s.jobs.find(j=>j.id===jid).state+' '+await column(p,jid));
 await say(p,Q); await show(p,'work'); await until(p,async()=>(await text(p,'work')).includes('STAND-IN'));
 s=await board(p); const a=s.jobs.find(j=>j.text===Q);
 ok('a question is a job in Work with the marked words and the model answer', !!a&&a.state==='done'&&!!a.answer&&(await text(p,'work')).includes(MARK)&&(await text(p,'work')).includes(a.answer.slice(0,30)), a&&a.answer);
 await show(p,'ledger'); await until(p,async()=>(await p.evaluate(()=>document.querySelector('.win [data-head]')?.textContent))===(await board(p)).head.slice(0,16));
 s=await board(p); const L=await text(p,'ledger');
 const shown=await p.locator('.win [data-live="ledger"] [data-entry]').count(), head=await p.evaluate(()=>document.querySelector('.win [data-live="ledger"] [data-head]')?.textContent);
 ok('Ledger shows the server entries, head, spend, and the marked job', shown===s.entries.length&&shown>0&&head===s.head.slice(0,16)&&L.includes(MARK)&&L.includes('$'+s.budget.spent)&&s.chain_ok, [shown,s.entries.length,head,s.total].join(' '));
 if(SHOTS) await p.screenshot({path:SHOTS+'/ledger.png'});
 ok('the three screens hold no sample data after use', !(await sample(p)).length, (await sample(p)).join(' | '));
 await show(p,'work'); const work=await text(p,'work');
 ok('no em dash or copy slash on the three screens', !/\u2014| \/ /.test(work+L+await (async()=>{await show(p,'decide'); return text(p,'decide');})()));
 ok('no page errors or console errors', !errors.length, errors.slice(0,4).join(' | '));
 ok('no request to an outside host', !outside.length, outside.slice(0,3).join(' '));
 console.log('screens_check: '+fails+' failed'); await b.close(); process.exit(fails?1:0);
})().catch(e=>{ console.log('FAIL  the run did not finish: '+e.message.slice(0,500)); process.exit(1); });
