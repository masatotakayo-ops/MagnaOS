/* The home widgets, toasts, and the command list, so that nothing the mockup made up is shown.
   Appended last, inside the page's own block. The paint law for windows and panels is truth.css. */
(function(){
 /* a toast is shown only when AURORA says it: the mockup's sample pop-ups are dropped */
 const raw=toast; toast=function(title,body,opts){ if(opts&&opts.server) return raw(title,body,opts); };
 /* the command bar keeps its input (Ask) and its "Open ..." commands, not the sample questions */
 /* a module of the mockup redefines the list 30 ms later, so the filter is set again after it */
 const onlyOpen=()=>{
  cmdList=function(){ const q=$('#cmdIn').value.toLowerCase(); const L=CMDS().filter(c=>/^Open /.test(c.l)&&c.l.toLowerCase().includes(q));
  cmdSel=Math.min(cmdSel,Math.max(0,L.length-1)); $('#cmdList').innerHTML=L.map((c,i)=>`<li class="${i===cmdSel?'sel':''}" data-i="${i}"><span>${esc(c.l)}</span><span>${c.h}</span></li>`).join('')||`<li><span>Ask AURORA</span><span>Enter</span></li>`; return L; };
 }; onlyOpen(); setTimeout(onlyOpen,80);
 const DESK=new URLSearchParams(location.search).get('desktop');
 /* Ask window: the mockup's input stays and reaches the service; above it, only the server's questions */
 document.addEventListener('submit',e=>{ const f=e.target; if(!f.matches||!f.matches('.wc > .aw > .chatf')) return; e.preventDefault(); e.stopImmediatePropagation();
  const i=f.querySelector('input'), v=i.value.trim(); if(v){ i.value=''; answer(v); } },true);
 const user=t=>`<bdi data-user style="white-space:pre-wrap;overflow-wrap:anywhere">${esc(t)}</bdi>`;
 let asked=null;                                              /* the last good read of the questions, or null */
 function askDraw(){ for(const aw of document.querySelectorAll('.win .wc > .aw')){
   let el=aw.querySelector(':scope > [data-live="ask"]');
   if(!el){ el=document.createElement('div'); el.dataset.live='ask'; el.style.cssText='flex:1;overflow:auto;padding:12px 16px'; aw.prepend(el); }
   const h=!asked?'<p class="lbl" role="status">The service cannot be reached.</p>':asked.map(j=>`<div class="card" data-asked="${esc(j.id)}" style="margin-bottom:8px"><b>${user(j.text)}</b><p>${j.answer?user(j.answer):'<span>Asking the model.</span>'}</p></div>`).join('')||'<p class="lbl">No questions yet</p>';
   if(el._h!==h) el.innerHTML=el._h=h; } }
 new MutationObserver(()=>{ if(document.querySelector('.win .wc > .aw:not(:has(> [data-live="ask"]))')) askDraw(); }).observe(document.querySelector('#wins'),{childList:true,subtree:true});
 const home=document.createElement('div'); home.id='aur-home'; document.body.appendChild(home);
 const card=(k,value,label)=>`<div class="card" data-home="${k}"><b>${esc(value)}</b><span class="lbl">${label}</span></div>`;
 let last='';
 /* the chat bar's status line, from the same read: how many decisions wait on this person */
 const strip=document.createElement('div'); strip.className='cb-status'; strip.dataset.live='status'; $('#cbar').prepend(strip);
 let said=''; const say=t=>{ if(t!==said) strip.innerHTML='<span class="cs-seg" role="status"><span>'+esc(said=t)+'</span></span>'; };
 const put=h=>{ if(h!==last) home.innerHTML=last=h; };
 async function pull(){
  try{ const r=await fetch('/board'+(DESK?'?desktop='+encodeURIComponent(DESK):''),{signal:AbortSignal.timeout(6000)}); if(!r.ok) throw 0; const B=await r.json();
   const n=s=>B.jobs.filter(j=>j.state===s).length;
   const w=B.decide.filter(d=>d.may_approve||d.may_refuse).length; say(w?w+' need'+(w===1?'s':'')+' you':'All quiet');
   asked=B.jobs.filter(j=>j.kind==='answer');
   put(card('decide',B.decide.filter(d=>d.may_approve||d.may_refuse).length,'Decisions you can make')+card('jobs',B.jobs.length,'Jobs on this desktop')+
    card('done',n('done'),'Jobs done')+card('spent','$'+(+B.budget.spent.toFixed(2)),'Spent on this desktop')+card('entries',B.total,'Signed entries'));
  }catch(e){ asked=null; say('The service cannot be reached.'); put('<div class="card" data-home="down"><span class="lbl">The service cannot be reached.</span></div>'); }
  askDraw(); setTimeout(pull,2000); }
 pull();
})();
