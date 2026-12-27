/* Joins the mockup to the running service. Ask, Work, Decide, and Ledger show what /state returns and
   nothing else: the mockup's sample jobs, decisions, and chat are emptied, and its demo timers cannot
   change a server job. The signed Ledger events drive the mockup's own handlers (AUR: bell, edge glow,
   sweep) and toast (badge). The mockup file is not edited. */
(function(){
 const Q=new URLSearchParams(location.search), MODE=Q.get('bridge'), DESK=Q.get('desktop'); // bridge: two controls for the test
 const NAIVE=MODE==='naive', AUTO=MODE==='autodecide';          // events only, and open Decide on hold
 const HELD={}, WARN={}, LOG=[];
 let JOBS=[], BUDGET={}, CHAIN=null, NOYES=[], seen=-1, loaded=false, busy=Promise.resolve();
 const withDesk=o=>DESK?Object.assign({desktop:DESK},o):o;
 const post=(path,body)=>fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(withDesk(body))})
  .then(async r=>{ const out=await r.json(); if(!r.ok) toast('AURORA refused',out.error,{quiet:true}); await pull(); return Object.assign({ok:r.ok},out); });

 /* ---------- the mockup's sample data leaves these screens ---------- */
 const empty=a=>{ if(a) a.splice(0,a.length); };
 empty(WORK); empty(st.pending); empty(st.decided); empty(st.done); empty(st.chat);

 /* ---------- one mockup work item per server job: its state can be read, never written by a demo timer ---------- */
 const COL={queued:'queued',running:'running',held:'running',verifying:'running',replan:'waiting',done:'done',failed:'stopped',cancelled:'stopped'};
 const COLS=[['queued','Queued'],['running','Running'],['waiting','Waiting on you'],['done','Done'],['stopped','Stopped']];
 const column=j=>j.held?'waiting':COL[j.state];
 const job=id=>JOBS.find(j=>j.id===id);
 const WS={queued:'scheduled',running:'running',waiting:'waiting',done:'done',stopped:'paused'};
 function item(id){ const o={id}; const get=(k,f)=>Object.defineProperty(o,k,{enumerable:true,get:f,set(){}});
  get('t',()=>job(id).text); get('own',()=>job(id).by); get('due',()=>''); get('upd',()=>''); get('s',()=>WS[column(job(id))]);
  get('g',()=>job(id).state==='done'?8:4); get('b',()=>[job(id).spent,job(id).cap]); get('now',()=>job(id).state);
  get('sim',()=>1);                        // the mockup's progress timers leave such an item alone
  return o; }
 function mirror(s){ JOBS=s.work; BUDGET=s.budget; CHAIN=s.chain_ok; NOYES=s.refuse_only||[];
  const newest=JOBS.slice().reverse();
  WORK.splice(0,WORK.length,...newest.map(j=>WORK.find(o=>o.id===j.id)||item(j.id)));
  for(const i of Object.keys(HELD)) delete HELD[i];
  for(const i of s.open){ const d=(s.decide||{})[i]; if(d) HELD[i]={id:i,title:d.title,body:d.body,job:d.job}; }
  st.pending.splice(0,st.pending.length,...Object.values(HELD).map(d=>({id:d.id,t:d.title,d:d.body,a:'Approve',risk:'Held'})));
  st.done.splice(0,st.done.length,...newest.filter(j=>j.state==='done').map(j=>[j.text,'']));
  if(!job(st.wsel)) st.wsel=JOBS.length?JOBS[JOBS.length-1].id:null; }

 /* ---------- Work ---------- */
 const mono=v=>`<span class="mono">${esc(v)}</span>`;
 const short=d=>Object.entries(d||{}).map(([k,v])=>k+' '+(typeof v==='object'?JSON.stringify(v):v)).join('; ').slice(0,160);
 const entries=list=>list.map(e=>`<div class="row" data-entry="${e.seq}"><span>${mono(e.seq)} ${mono(e.type)} ${mono(short(e.data))}</span><span class="lbl">${mono(e.actor)}</span></div>`).join('');
 const card=j=>`<button class="kd ${column(j)==='waiting'?'wait':''} ${st.wsel===j.id?'sel':''}" data-wo="${esc(j.id)}"><span class="r1">${mono(j.id)}<span>${esc(j.state)}</span></span><span class="t">${esc(j.text)}</span><span class="r3"><span>${esc(j.by)}</span>${mono(j.spent+' of '+j.cap)}</span></button>`;
 function detail(){ const j=job(st.wsel); if(!j) return '<div class="empty">No work yet. Ask AURORA to start a job.</div>';
  return `${mono(j.id)}<h2 class="h1">${esc(j.text)}</h2><p class="sub" data-jobstate>${esc(j.state)}${j.held?', waiting on a decision':''}</p>
  <div class="row"><span class="lbl">Asked by</span><span>${esc(j.by)}</span></div><div class="row"><span class="lbl">Spent, in credits</span>${mono(j.spent+' of '+j.cap)}</div>
  ${j.result?`<div class="card"><b>Answer from the model, not fact-checked</b><p style="white-space:pre-wrap">${esc(j.result)}</p></div>`:''}
  ${j.evidence.length?`<div class="card"><b>Evidence</b>${j.evidence.map(x=>`<p>${esc(x)}</p>`).join('')}</div>`:''}
  <h3 class="h1" style="font-size:15px;margin-top:14px">Ledger entries</h3><div data-jobledger>${entries(LOG.filter(e=>e.job===j.id))}</div>`; }
 function workBody(){ const keep=j=>st.wf!=='done'||column(j)==='done';
  const list=JOBS.filter(keep);
  return `<div class="ws kbw nonav"><div class="kb"><div class="kbb" data-keep="b">${COLS.map(([k,l])=>{ const c=list.filter(j=>column(j)===k).reverse();
   return `<section class="kc" data-col="${k}" aria-label="${l}"><div class="kch"><span>${l}</span><span class="n">${c.length}</span></div><div class="kcl">${c.map(card).join('')||'<div class="kempty">Nothing here</div>'}</div></section>`; }).join('')}</div>
   <div data-keep="d" style="overflow:auto;padding:14px 16px;max-height:45%">${detail()}</div></div></div>`; }

 /* ---------- Decide ---------- */
 function decideBody(){ const warn=Object.entries(WARN).map(([j,w])=>`<div class="card" data-slice-warn="${esc(j)}"><b>${esc(w)}</b><p>${esc(j)} is close to its budget.</p></div>`).join('');
  const open=Object.values(HELD).map(d=>`<div class="card need" data-slice="${esc(d.id)}"><b>${esc(d.title)}</b><p style="white-space:pre-wrap">${esc(d.body)}</p>${NOYES.includes(d.id)?'<p>Refuse only.</p>':`<button class="btn" type="button" data-slice-ok="${esc(d.id)}">Approve</button>`} <button class="btn" type="button" data-slice-no="${esc(d.id)}">Reject</button></div>`).join('');
  const done=LOG.filter(e=>e.type==='decision.done').reverse().map(e=>`<div class="row" data-decided="${esc(e.data.id)}"><span>${mono(e.data.id)} ${esc(e.data.outcome)}</span><span class="lbl">${esc(e.data.by||e.actor)}</span></div>`).join('');
  return `<div style="padding:14px 16px;overflow:auto;height:100%">${warn}<div class="nh">Waiting on you ${mono(Object.keys(HELD).length)}</div>${open||'<div class="empty">Nothing waiting.</div>'}<div class="nh" style="margin-top:14px">Decided</div>${done||'<div class="kempty">Nothing yet</div>'}</div>`; }

 /* ---------- Ledger: budget, spend per job, and the signed Work Ledger ---------- */
 function ledgerBody(){ const limit=BUDGET.limit==null?'no limit':BUDGET.limit;
  return `<div style="padding:4px 2px"><h2 class="h1">Spend and Work Ledger</h2><p class="sub" data-chain>${CHAIN===null?'Loading':CHAIN?'Every signature verifies.':'The Ledger does not verify.'}</p>
  <div class="row"><span class="lbl">Desktop spend, in credits</span><span data-spent>${mono((BUDGET.spent||0)+' of '+limit)}</span></div>
  <form data-budget class="acts"><input class="fi" name="amount" inputmode="numeric" placeholder="New budget" aria-label="New budget"><button class="btn o" type="submit">Ask to change the budget</button></form>
  ${JOBS.slice().reverse().map(j=>`<div class="row" data-spend="${esc(j.id)}"><span>${mono(j.id)} ${esc(j.text)}</span>${mono(j.spent)}</div>`).join('')||'<div class="kempty">No spend yet</div>'}
  <h3 class="h1" style="font-size:15px;margin-top:16px">Work Ledger, ${mono(LOG.length)} entries</h3><div data-workledger>${entries(LOG.slice(-200).reverse())}</div></div>`; }

 if(!NAIVE){ APPS.work.body=workBody; APPS.decide.body=decideBody; APPS.decide.mount=null;
  APPS.work.mount=null;
  /* the mockup registers its spend ledger app in a timer (260 ms), so ours is set after the last of those (420 ms) */
  setTimeout(()=>{ Object.assign(APPS.ledger,{name:'Ledger',title:'Ledger',sub:'Spend and signed history',body:ledgerBody,mount:null}); if(st.wins.ledger) upd('ledger'); },700); }
 const redraw=()=>{ for(const id of ['work','decide','ledger']) if(st.wins[id]){ const f=document.activeElement; if(!(f&&st.wins[id].contains(f)&&f.tagName==='INPUT')) upd(id); } renderSimple(); renderDock(); };

 /* the 'Now' view drops a finished job, so show all work */
 const showWork=()=>{ open('work'); st.wf='all'; upd('work'); };
 /* The mockup's own watchers announce a longer pending list, and an approve, by themselves. Only the Ledger does that here. */
 const _emit=AUR.emit; AUR.emit=function(type,data){ if(type==='decision.needed'&&data&&data.source==='pending') return; return _emit.apply(AUR,arguments); };
 function apply(e){
  if(!NAIVE&&e.type==='job.created'&&(job(e.job)||{}).kind!=='answer') showWork();
  AUR.emit(e.type,e.data);                 // the Ledger entry, unchanged
  if(NAIVE) return;
  if(e.type==='decision.needed') toast(e.data.title,e.data.body,{quiet:true});
  if(e.type==='budget.warn'){ WARN[e.data.id]='Budget at '+Math.round(100*e.data.used/e.data.cap)+' percent';
   toast(WARN[e.data.id],e.data.id+' is close to its budget. Agents keep working, and you can raise the cap.',{quiet:true,icon:'work'}); }
  if(e.type==='verify.fail') toast('Replan','The checker could not confirm '+e.job+'. Fix the evidence, then say run it again.',{quiet:true}); }
 /* one pull at a time, so two answers can never replay an event twice. The first pull only loads: history rings no bell. */
 let last='';
 function pull(){ return busy=busy.then(async()=>{ const r=await fetch('/state?after='+seen+(DESK?'&desktop='+encodeURIComponent(DESK):'')); if(!r.ok) return;
   const s=await r.json(), fresh=s.events.filter(e=>e.seq>seen); if(fresh.length) seen=fresh[fresh.length-1].seq; LOG.push(...fresh);
   const now=JSON.stringify([s.work,s.open,s.budget,s.chain_ok,seen]), changed=now!==last; last=now;
   if(!NAIVE) mirror(s);
   if(!loaded){ loaded=true; if(!NAIVE) for(const e of fresh) if(e.type==='budget.warn') WARN[e.data.id]='Budget at '+Math.round(100*e.data.used/e.data.cap)+' percent'; if(!NAIVE) redraw(); return; }
   if(changed&&!NAIVE) redraw();
   for(const e of fresh) apply(e);
   if(changed&&!NAIVE&&AUTO&&Object.keys(HELD).length&&!st.wins.decide) open('decide');
   else if(changed&&!NAIVE&&fresh.length) redraw(); }).catch(e=>console.error(e)); }

 /* ---------- answers from a person, sent to the service and never applied on the page ---------- */
 const decide=(id,decision)=>post('/decide',{id,decision});
 document.addEventListener('click',e=>{ const b=e.target.closest&&e.target.closest('[data-slice-ok]'); if(b){ b.disabled=true; if(!AUTO) showWork(); decide(b.dataset.sliceOk,'approve'); } });
 document.addEventListener('click',e=>{ const b=e.target.closest&&e.target.closest('[data-slice-no]'); if(b){ b.disabled=true; decide(b.dataset.sliceNo,'deny'); } });
 document.addEventListener('submit',e=>{ const f=e.target.closest&&e.target.closest('form[data-budget]'); if(!f) return; e.preventDefault(); const v=f.amount.value.trim(); f.amount.value=''; f.amount.blur();
  if(v&&isFinite(+v)) post('/budget',{amount:+v}); else toast('AURORA refused','A budget is a number, zero or more.',{quiet:true}); });
 /* the mockup's Simple mode and widgets have their own buttons for a held item: the same service call */
 setTimeout(()=>{ const a=approve, r=reject; approve=function(id){ if(HELD[id]) return void decide(id,'approve'); return a.apply(this,arguments); };
  reject=function(id){ if(HELD[id]) return void decide(id,'deny'); return r.apply(this,arguments); }; },0);

 /* ---------- Ask: the Ask bar, the Ask window, and the command bar all reach the service ---------- */
 async function say(q){ q=String(q||'').trim(); if(!q) return; const m={who:'AURORA',wait:1}; st.chat.push({me:1,t:q},m); chatDraw();
  const out=await post('/say',{text:q}).catch(e=>({ok:false,error:'The service cannot be reached.'}));
  Object.assign(m,{wait:0,t:out.ok?out.said:out.error}); if(out.ok&&out.job){ m.act='work'; m.actL='Open '+out.job+' in Work'; st.wsel=out.job; st.wf='all';
   toast('AURORA answered '+out.job,out.said,{quiet:true}); if(!st.wins.ask) open('ask'); }
  chatDraw(); }
 if(!NAIVE) answer=function(q){ say(q); };

 /* the sidebar counts the mockup's sample flows; no service counts flows yet */
 document.head.insertAdjacentHTML('beforeend','<style>.au-it[data-au="scheduled"] .au-n{display:none}</style>');
 if(!NAIVE){ renderSimple(); renderDock(); }
 pull(); setInterval(()=>{ if(!document.hidden) pull(); },3000);
 window.SLICE={ask:t=>post('/ask',{text:t}),approve:id=>decide(id,'approve'),pull,card:id=>WORK.find(o=>o.id===id)};
})();
