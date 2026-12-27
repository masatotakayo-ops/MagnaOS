/* Feeds the signed Ledger events into the mockup, in seq order, and uses the mockup's own handlers:
   AUR (bell, edge glow, sweep), its Work window (data-wo gives the handlers a window to find),
   its Decide window, toast (badge), and its command bar (answer). The mockup file is not edited. */
(function(){
 const MODE=new URLSearchParams(location.search).get('bridge'); // two controls for the test:
 const NAIVE=MODE==='naive', AUTO=MODE==='autodecide';          // events only, and open Decide on hold
 const HELD={}, WARN={}, TEXTS={}, ANS={}; let NOYES=[]; let seen=-1, job=null, text='', busy=Promise.resolve();
 const post=(path,body)=>fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
  .then(async r=>{ const out=await r.json(); if(!r.ok) toast('AURORA refused',out.error,{quiet:true}); await pull();
   if(r.ok&&out.job) reply(out.job,out.said); });
 /* The model's words, shown as text only: toast() takes markup, so they are escaped. */
 const reply=(id,said)=>{ const o=WORK.find(x=>x.id===id); if(o){ o.now=said; if(st.wins.work) upd('work'); }
   toast('AURORA answered '+id,said,{quiet:true}); };
 const card=id=>WORK.find(o=>o.id===(id||job));
 function paint(s,id){ const o=card(id); if(!o) return; if(s) o.s=s; if(st.wins.work) upd('work'); }
 /* the 'Now' view drops a finished job, so show all work */
 const showWork=()=>{ open('work'); st.wf='all'; upd('work'); };
 function show(e){ if(e.type!=='job.created') return;
  job=e.job; if(card()) return; const o=JSON.parse(JSON.stringify(WORK[0],(k,v)=>k==='det'?undefined:v));
  Object.assign(o,{id:job,t:TEXTS[job]||text,own:e.actor,s:'running',upd:'now',due:'Today',b:[0,1],dec:null,det:undefined,sim:1,g:6,now:'Running in the slice (mock worker).'});
  if(job in ANS) o.now=ANS[job]||'Asking the model.';
  WORK.splice(0,0,o);                      // not unshift: the mockup would emit work.started itself
  showWork(); }
 function apply(e){
  if(!NAIVE) show(e);
  AUR.emit(e.type,e.data);                 // the Ledger entry, unchanged
  if(NAIVE) return;
  if(e.type==='decision.needed'){ HELD[e.data.id]=e.data; toast(e.data.title,e.data.body,{quiet:true}); drawDecide(); }
  if(e.type==='decision.done'){ delete HELD[e.data.id]; drawDecide(); }
  if(e.type==='worker.held') paint('held',e.job);
  if(e.type==='worker.released') paint('running',e.job);
  if(e.type==='budget.warn'){ WARN[e.data.id]='Budget at '+Math.round(100*e.data.used/e.data.cap)+' percent';
   toast(WARN[e.data.id],e.data.id+' is close to its budget. Agents keep working, and you can raise the cap.',{quiet:true,icon:'work'}); drawDecide(); }
  if(e.type==='verify.pass') paint('done',e.job);
  if(e.type==='job.failed'){ const o=card(e.job); if(o) o.now='Failed. The Ledger says why.'; paint('paused',e.job); }
  if(e.type==='verify.fail'){ const o=card(e.job); if(o) o.now='Replan: the checker could not confirm the result.'; paint('waiting',e.job);
   toast('Replan', 'The checker could not confirm '+e.job+'. Fix the evidence, then say run it again.',{quiet:true}); } }
 /* The card law: status comes from /state. Events animate, they do not decide. */
 const SHOW={running:'running',held:'held',verifying:'running',replan:'waiting',done:'done',failed:'paused',cancelled:'paused'};
 function settle(s){ let ch=0; for(const [id,state] of Object.entries(s.jobs||{})){ const o=card(id); if(!o||!o.sim) continue;
   const asks=Object.values(s.decide||{}).some(d=>d.job===id), want=state==='queued'?(asks?'waiting':'scheduled'):SHOW[state];
   const g=want==='done'?8:6; if(o.s!==want||o.g!==g){ o.s=want; o.g=g; ch=1; } }
   if(ch&&st.wins.work) upd('work'); }
 /* one pull at a time, so two answers can never replay an event twice */
 function pull(){ return busy=busy.then(async()=>{ const res=await fetch('/state?after='+seen); if(!res.ok) return; const s=await res.json(); text=s.text; NOYES=s.refuse_only||[];
   for(const [j,a] of Object.entries(s.answers||{})) { TEXTS[j]=a.text; ANS[j]=a.answer; }
   for(const e of s.events){ if(e.seq<=seen) continue; seen=e.seq; apply(e); } settle(s); }).catch(e=>console.error(e)); }
 /* Decide: our cards go on top of the mockup's own. Not st.pending: its watcher and approve() emit events of their own. */
 const _body=APPS.decide.body;
 APPS.decide.body=function(){ return Object.entries(WARN).map(([j,w])=>`<div class="card" data-slice-warn="${esc(j)}"><b>${esc(w)}</b><p>${esc(j)} is close to its budget.</p></div>`).join('')+Object.values(HELD).map(d=>`<div class="card need" data-slice="${esc(d.id)}"><b>${esc(d.title)}</b><p style="white-space:pre-wrap">${esc(d.body)}</p>${NOYES.includes(d.id)?'<p>Refuse only.</p>':`<button class="btn" type="button" data-slice-ok="${esc(d.id)}">Approve</button>`} <button class="btn" type="button" data-slice-no="${esc(d.id)}">Reject</button></div>`).join('')+_body.apply(this,arguments); };
 /* Work and Decide share one window in the mockup, so opening Decide closes the job's window. Never open it unasked. */
 function drawDecide(){ if(st.wins.decide) upd('decide'); else if(AUTO&&Object.keys(HELD).length) open('decide'); }
 document.addEventListener('click',e=>{ const b=e.target.closest&&e.target.closest('[data-slice-ok]'); if(b){ b.disabled=true; if(!AUTO) showWork(); post('/decide',{id:b.dataset.sliceOk,decision:'approve'}); } });
 document.addEventListener('click',e=>{ const b=e.target.closest&&e.target.closest('[data-slice-no]'); if(b){ b.disabled=true; post('/decide',{id:b.dataset.sliceNo,decision:'deny'}); } });
 /* Ask: text typed in the mockup's command bar that matches no command reaches answer() */
 if(!NAIVE) answer=function(q){ q=String(q||'').trim(); if(q) post('/say',{text:q}); };
 if(!NAIVE){ pull(); setInterval(()=>{ if(!document.hidden) pull(); },4000); }
 window.SLICE={ask:t=>{ return post('/ask',{text:t}); },approve:id=>post('/decide',{id,decision:'approve'}),pull,card};
})();
