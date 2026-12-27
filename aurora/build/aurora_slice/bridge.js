/* The served interface. Two things, both from the server:
   1. The signed Ledger events go into the mockup's own handlers (bell, edge glow, sweep), in seq order.
   2. The Work, Decide, and Ledger screens are drawn from GET /board and nothing else. The mockup's sample
      orders, sample decisions, and sample spend are replaced, so no timer of the mockup can change what a
      job is shown as: a queued job is shown as queued until the server says otherwise.
   The command bar's words go to the service. The mockup file is not edited. */
(function(){
 const MODE=new URLSearchParams(location.search).get('bridge'); // two controls for the test:
 const NAIVE=MODE==='naive', AUTO=MODE==='autodecide';          // events only, and open Decide on hold
 const WARN={}; let seen=-1, busy=Promise.resolve(), LIVE=null, DOWN='', READING=0;
 const READ_MS=8000;   // a read with no answer in this time counts as a lost service
 const DESK=new URLSearchParams(location.search).get('desktop');   // ?desktop=plant: which of the person's desktops
 const at=path=>DESK?path+(path.includes('?')?'&':'?')+'desktop='+encodeURIComponent(DESK):path;
 const lostAsk=()=>toast('AURORA is unavailable','Your request may not have reached the service. Look in Work when it answers again.',{server:true,quiet:true});
 const notSent=()=>toast('AURORA is unavailable','Nothing was sent. Try again when it answers.',{server:true,quiet:true});
 const post=(path,body)=>DOWN?Promise.resolve(notSent()):fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(DESK?Object.assign({desktop:DESK},body):body)})
  .then(async r=>{ const out=await r.json(); if(!r.ok) toast('AURORA refused',out.error,{server:true,quiet:true}); await pull();
   if(r.ok&&out.job) toast('AURORA answered '+out.job,out.said,{server:true,quiet:true}); }).catch(lostAsk);   // toast() escapes its text
 /* state of a server job -> [column, label, pill, step of 8] */
 const COLS=[['queued','Queued'],['waiting','Waiting on you'],['running','Running'],['held','Held'],['replan','Replan'],['done','Done'],['failed','Failed'],['cancelled','Cancelled']];
 const STEP={queued:0,waiting:6,running:3,held:5,replan:4,done:8,failed:4,cancelled:0};
 const columnOf=j=>j.state==='queued'&&j.open.length?'waiting':j.state==='verifying'?'running':j.state;
 const label=k=>(COLS.find(c=>c[0]===k)||[k,k])[1];
 const PILL={waiting:'b',running:'b',held:'r',replan:'b',done:'g',failed:'r'};
 const pill=k=>`<span class="pill ${PILL[k]||''}">${esc(label(k))}</span>`;
 const money=n=>'<span class="mono">$'+esc(+(+n).toFixed(2))+'</span>';
 const u=t=>`<bdi data-user>${esc(t)}</bdi>`;   // words a person or an agent wrote: never translated
 /* a decision's title: AURORA's opening words are translated, what follows is what was written */
 const HEAD=/^(Start the worker:|Send to [^:]+:|Worker asks:|The worker wants to use:) ([\s\S]*)$/;
 const title=t=>{ const m=String(t).match(HEAD); return m?`<span>${esc(m[1])}</span> ${u(m[2])}`:`<span>${esc(t)}</span>`; };
 const note=t=>HEAD.test(t)?title(t):`<span>${esc(t)}</span>`;
 const now=j=>j.kind==='answer'&&j.answer?u(j.answer):j.state==='done'&&!j.open.length&&j.kind!=='answer'?j.evidence.map(x=>`<span>${esc(x)}</span>`).join(', '):esc(line(j));
 const line=j=>j.kind==='answer'?(j.answer||(j.state==='running'?'Asking the model.':label(columnOf(j))))
  :j.state==='replan'?'Replan: the checker could not confirm the result.':j.open.length?'Waits for a decision.':j.state==='done'?j.evidence.join(', '):label(columnOf(j));
 const openBtn=(app,text)=>`<button class="btn o" type="button" data-live-open="${app}">${text}</button>`;
 const empty=text=>`<div class="kempty">${text}</div>`;
 /* No answer from the server, no data on screen: a labelled notice stands where the screen was. */
 const away=(app,name)=>`<div data-live="${app}"${DOWN?' data-unavailable':''} style="padding:16px"><p class="lbl" role="status">${DOWN?name+' is unavailable. The service did not answer. Nothing is shown until it answers again.':'Reading from the service.'}</p></div>`;
 const jobs=()=>LIVE?LIVE.jobs.slice().reverse():[];

 const holds=()=>LIVE?LIVE.decide:[];
 const can=d=>d.may_approve||d.may_refuse;       // the server says what this person may do
 const mine=j=>holds().some(d=>d.job===j.id&&can(d));
 function workBody(){ if(!LIVE) return away('work','Work');
   const L=jobs(), cols=COLS.filter(([k])=>['waiting','running','done'].includes(k)||L.some(j=>columnOf(j)===k));
  const card=j=>{ const k=columnOf(j); return `<div class="kd" tabindex="0" data-wo="${esc(j.id)}" data-fwd="1" style="cursor:default;height:auto"><span class="r1"><span class="mono">${esc(j.id)}</span>${k==='waiting'&&!mine(j)?'<span class="pill b">Waiting</span>':pill(k)}</span><span class="t">${u(j.text)}</span>
   <span class="lbl" data-now style="white-space:pre-wrap;overflow-wrap:anywhere">${now(j)}</span><span class="r3"><span class="lbl">Asked by ${u(j.asker)}</span><span class="lbl">${money(j.spent)} of ${money(j.cap)}</span></span>${j.open.length?openBtn('decide',mine(j)?'Decide':'Open Decide'):''}</div>`; };
  return `<div class="ws kbw nonav" data-live="work"><div class="kb"><div class="kbt"><span class="lbl"><span class="mono">${L.length}</span> job${L.length===1?'':'s'} on this desktop</span><span style="margin-left:auto">${openBtn('ledger','Ledger')}</span></div>
   <div class="kbb" data-keep="b">${cols.map(([k,l])=>{ const C=L.filter(j=>columnOf(j)===k), n=k==='waiting'&&C.some(j=>!mine(j))?'Waiting':l; return `<section class="kc" data-col="${k}" aria-label="${n}"><div class="kch"><span>${n}</span><span class="n mono">${C.length}</span></div><div class="kcl">${C.map(card).join('')||empty('Nothing here')}</div></section>`; }).join('')}</div></div></div>`; }

/* a service that does not answer: a notice, with nothing to approve. It goes when the server drops it. */
 const outages=()=>((LIVE&&LIVE.outages)||[]).map(o=>`<div class="card need" role="status" data-outage="${esc(o.service)}" style="margin-bottom:12px"><b>${esc(o.title)}</b><p>${esc(o.body)}</p><span class="lbl">Not answering since <span class="mono">${esc(new Date(o.since*1000).toISOString().slice(11,19))} UTC</span></span></div>`).join('');
 const downs=b=>JSON.stringify((b.outages||[]).map(o=>o.service));
 function decideBody(){ if(!LIVE) return away('decide','Decide');
   const D=LIVE?LIVE.decide:[];
  const M=D.filter(can), O=D.filter(d=>!can(d));   // mine to decide, and the others
  const warns=Object.entries(WARN).map(([j,w])=>`<div class="card" data-slice-warn="${esc(j)}"><b>${esc(w)}</b><p>${esc(j)} is close to its budget.</p></div>`).join('');
  const card=d=>`<div class="card${can(d)?' need':''}" data-slice="${esc(d.id)}" style="margin-bottom:12px"><span class="lbl"><span class="mono">${esc(d.id)}</span>${d.job?', job <span class="mono">'+esc(d.job)+'</span>':''}, owner ${u(d.owner)}</span><br><b style="overflow-wrap:anywhere">${title(d.title)}</b><p style="white-space:pre-wrap;overflow-wrap:anywhere">${/^(Stopped by budget|Budget set to)/.test(d.body)?esc(d.body):u(d.body)}</p>${d.warning?'<p>'+esc(d.warning)+'</p>':''}${d.may_approve?`<button class="btn" type="button" data-slice-ok="${esc(d.id)}">Approve</button> `:''}${d.may_refuse?(d.may_approve?'':'<p>Refuse only.</p>')+`<button class="btn o" type="button" data-slice-no="${esc(d.id)}">Reject</button>`:'<p>Only the asker or an admin can decide this.</p>'}</div>`;
  const done=(LIVE?LIVE.decided:[]).map(x=>`<div class="row"><span><span class="mono">${esc(x.id)}</span> <span>${esc(x.outcome)}</span></span><span class="lbl"><span>by</span> ${u(x.by)}</span></div>`).join('');
  return `<div data-live="decide" style="padding:16px;overflow:auto;height:100%;box-sizing:border-box">${outages()}<div class="nh">Waiting on you <span class="mono">${M.length}</span></div>${warns}${M.map(card).join('')||empty(LIVE?'Nothing waits on you':'')}${O.length?`<div class="nh" style="margin-top:14px">Waiting on others</div>${O.map(card).join('')}`:''}<div class="nh" style="margin-top:14px">Decided</div>${done||empty(LIVE?'Nothing decided yet':'')}</div>`; }

 function ledgerBody(){ const B=LIVE;
  if(!B) return away('ledger','Ledger');
  const spend=jobs().map(j=>`<div class="row"><span><span class="mono">${esc(j.id)}</span> ${u(j.text)}</span><span>${money(j.spent)}</span></div>`).join('');
  const rows=B.entries.map(e=>`<div class="row" data-entry="${e.seq}"><span><span class="mono">${e.seq}</span> <span class="mono" data-type="${esc(e.type)}">${esc(e.type)}</span> ${note(e.note)}</span><span class="lbl">${u(e.actor)}${e.job?', <span class="mono">'+esc(e.job)+'</span>':''}</span></div>`).join('');
  return `<div data-live="ledger" style="padding:4px 2px"><h2 class="h1">${money(B.budget.spent)} spent</h2><p class="sub">${B.budget.limit==null?'No desktop budget is set.':'Desktop budget '+money(B.budget.limit)+'.'} ${B.chain_ok?'Every signature verifies.':'The signed record does not verify.'}</p>
   <div class="nh">Spend by job</div>${spend||empty('No jobs yet')}<div class="nh" style="margin-top:14px">Signed entries, newest first <span class="mono">${B.total}</span></div><p class="lbl">Head <span class="mono" data-head>${esc(B.head.slice(0,16))}</span></p>${rows}</div>`; }

 /* Put the server's picture into the mockup's own lists, so its widgets, dock badge, and simple mode agree. */
 function fill(){ if(!LIVE) return;
  WORK.splice(0,WORK.length,...jobs().map(j=>({id:j.id,t:j.text,own:j.asker,s:columnOf(j),now:line(j),due:'No date',upd:'',g:STEP[columnOf(j)]||0,b:[+j.spent.toFixed(2),j.cap],dec:(j.open[0]||null)})));
  st.pending.splice(0,st.pending.length,...LIVE.decide.filter(d=>d.may_approve).map(d=>({id:d.id,t:d.title,d:d.body,a:'Approve',risk:'Waits for a person'})));
  for(const d of LIVE.decide) DX[d.id]={wo:d.job||'',due:'now',ap:d.owner,ev:'In the Ledger',fail:'',to:{}};
  st.decided.splice(0,st.decided.length,...LIVE.decided.map(x=>[x.id+' '+x.outcome,'by '+x.by])); }
 function draw(){ for(const id of ['work','decide','ledger']) if(st.wins[id]) upd(id); renderDock(); renderWidgets(); renderSimple();
  const bar=document.getElementById('aulive'); if(bar) bar.style.display=LIVE?'':'none';   // its "All quiet" is read from the emptied lists
  if(AUTO&&LIVE&&LIVE.decide.length&&!st.wins.decide) open('decide'); }   // Work and Decide share one window: never open it unasked

 function apply(e){
  AUR.emit(e.type,e.data);                 // the Ledger entry, unchanged
  if(NAIVE) return;
  if(e.type==='decision.needed') toast(e.data.title,/^\s*([\[{<"]|$)|[0-9a-f]{8}-[0-9a-f]{4}-/.test(e.data.body||'')?'Open Decide to read the details.':e.data.body,{server:true,quiet:true});
  if(e.type==='budget.warn'){ WARN[e.data.id]='Budget at '+Math.round(100*e.data.used/e.data.cap)+' percent';
   toast(WARN[e.data.id],e.data.id+' is close to its budget. Agents keep working, and you can raise the cap.',{server:true,quiet:true,icon:'work'}); }
  if(e.type==='verify.fail') toast('Replan','The checker could not confirm '+e.job+'. Fix the evidence, then say run it again.',{server:true,quiet:true}); }
 const get=async path=>{ const r=await fetch(at(path),{signal:AbortSignal.timeout(READ_MS)}); if(!r.ok) throw new Error(path+' '+r.status); return r.json(); };
 /* One pull at a time, so two answers can never replay an event twice. One request brings the picture and the
    new events. The screens are filled first, so the mockup's handlers find the job's card when its event arrives. */
 /* A failed or unanswered read empties every list the server filled, the mockup's own included. */
 function lost(e){ DOWN=String(e); if(NAIVE) return; LIVE=null;
  for(const d of st.pending) delete DX[d.id];
  WORK.splice(0,WORK.length); st.pending.splice(0,st.pending.length); st.decided.splice(0,st.decided.length);
  draw(); }
 function pull(){ READING++; return busy=busy.then(async()=>{
   const b=await get('/board?after='+seen), first=!LIVE, changed=first||LIVE.head!==b.head||downs(LIVE)!==downs(b)||!!DOWN; DOWN=''; LIVE=b;
   if(NAIVE){ for(const e of b.events){ if(e.seq<=seen) continue; seen=e.seq; apply(e); } return; }
   if(!changed) return;
   fill(); if(!first&&b.events.some(e=>e.type==='job.created')&&!st.wins.decide) open('work');
   draw();
   for(const e of b.events){ if(e.seq<=seen) continue; seen=e.seq; apply(e); }
   draw();
  }).catch(lost).finally(()=>{ READING--; }); }

 /* The mockup's own modules register their windows on timers (the longest 420 ms): these replacements come last. */
 if(!NAIVE) setTimeout(()=>{
  Object.assign(STATUS,{queued:['Queued',''],replan:['Replan','b'],failed:['Failed','r'],cancelled:['Cancelled','']});
  Object.assign(APPS.work,{sub:'Every job on this desktop',body:workBody,mount:null});
  Object.assign(APPS.decide,{sub:'Everything waiting on you',body:decideBody,mount:null});
  Object.assign(APPS.ledger,{name:'Ledger',title:'Ledger',sub:'Spend and the signed record',body:ledgerBody,mount:null});
  WORK.splice(0,WORK.length); st.pending.splice(0,st.pending.length); st.decided.splice(0,st.decided.length);
  /* the mockup reads an empty list as "nothing waits on you": with no answer from the server, say that instead */
  const wait=()=>DOWN?'AURORA is unavailable':'Reading from the service';
  for(const k of ['work','decide']){ const r=SYS[k].r; SYS[k].r=z=>LIVE?r(z):`<div class="ws2" data-unavailable-widget>${wait()}</div>`; }
  const simple=renderSimple; renderSimple=function(){ simple(); if(!LIVE){ $('#greetN').textContent=wait(); $('#needs').innerHTML=''; } };
  st.pending.push=function(){ return this.length; };   // the mockup's later sample decisions (one comes after 45 s) stay out
  /* the mockup announces any growth of st.pending as a new decision: the Ledger event already did */
  const _emit=AUR.emit; AUR.emit=function(type,data){ if(data&&data.source==='pending') return; return _emit.apply(AUR,arguments); };
   /* Ask: text typed in the mockup's command bar that matches no command reaches answer() */
  answer=function(q){ q=String(q||'').trim(); if(q) post('/say',{text:q}); };
  /* capture: the mockup's own approve buttons for a server hold must reach the server, not its sample logic */
  document.addEventListener('click',e=>{ const t=e.target.closest&&e.target.closest('[data-slice-ok],[data-slice-no],[data-approve],[data-reject],[data-live-open]'); if(!t) return;
   const d=t.dataset; if(d.liveOpen){ e.stopPropagation(); open(d.liveOpen); return; }
   const id=d.sliceOk||d.sliceNo||d.approve||d.reject; if(!LIVE||!LIVE.decide.some(x=>x.id===id)) return;
   e.stopPropagation(); e.preventDefault(); t.disabled=true; const yes=!!(d.sliceOk||d.approve);
   if(yes&&!AUTO) open('work');
   post('/decide',{id,decision:yes?'approve':'deny'}); },true);
  renderDock(); draw(); setInterval(()=>{ if(!READING) pull(); },2000); pull();
 },600);
 window.AURORA_OPEN=open; window.AURORA_APPS=()=>Object.keys(APPS); window.SLICE={ask:t=>post('/ask',{text:t}),approve:id=>post('/decide',{id,decision:'approve'}),pull,card:id=>WORK.find(o=>o.id===id)};
 if(NAIVE) setInterval(pull,2000);
})();
