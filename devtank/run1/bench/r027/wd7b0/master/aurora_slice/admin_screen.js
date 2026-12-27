/* Admin center window: every row comes from GET /admin, every change goes to the service.
   It replaces the mockup's sample console. Appended inside the page's own block. */
(function(){
 const MONO="font-family:'DM Mono',monospace;font-weight:400", ROW="display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin:6px 0";
 let note='', drawn='', began=0, painted=0;
 const box=()=>document.querySelector('[data-adm]');
 const get=async u=>{ const r=await fetch(u); const o=await r.json(); if(r.status===503) o.error='The Admin center cannot reach the people directory. It will try again.'; return [r.ok,o]; };
 const btn=(a,attrs,label)=>`<button class="btn o sm" data-adm-do="${a}" ${attrs}>${label}</button>`;
 const name=k=>k.replace(/_/g,' ').replace(/^./,c=>c.toUpperCase());
 function person(u){
  return `<div class="card" style="${ROW}" data-adm-user="${esc(u.username)}"><b style="font-weight:600;min-width:120px">${esc(u.name)}</b><span style="${MONO}">${esc(u.username)}</span><span data-adm-role style="${MONO}">${esc(u.role)}</span><span>${u.desktops.map(d=>esc(name(d))).join(', ')}</span>`+
   (u.offer.length?`<select style="font:500 13px Inter,sans-serif" aria-label="New role for ${esc(u.username)}" data-adm-sel="${esc(u.id)}">${u.offer.map(r=>`<option>${r}</option>`).join('')}</select>${btn('role',`data-id="${esc(u.id)}"`,'Change role')}`:'')+'</div>'; }
 const waiting=w=>`<div class="card" style="${ROW}" data-adm-waiting="${esc(w.id)}"><span>${esc(w.name)}: <span style="${MONO}">${esc(w.was)}</span> to <span style="${MONO}">${esc(w.role)}</span></span>`+
   (w.may_decide?btn('yes',`data-id="${esc(w.id)}"`,'Approve'):'<span>Waiting for another admin</span>')+btn('no',`data-id="${esc(w.id)}"`,'Deny')+'</div>';
 function desk(d){
  if(!d.on) return `<div class="card" style="${ROW}" data-adm-desk="${esc(d.key)}"><b style="font-weight:600">${esc(name(d.key))}</b><span>You are not on this desktop</span></div>`;
  return `<div class="card" style="${ROW}" data-adm-desk="${esc(d.key)}"><b style="font-weight:600;min-width:120px">${esc(name(d.key))}</b><span>Spent <span style="${MONO}" data-adm-spent>${d.spent}</span></span><span>Budget <span style="${MONO}" data-adm-limit>${d.limit==null?'none':d.limit}</span></span>`+
   (d.may_change?`<input type="number" min="0" style="${MONO};width:110px" aria-label="New budget for ${esc(name(d.key))}" data-adm-amount="${esc(d.key)}">${btn('budget',`data-desk="${esc(d.key)}"`,'Set budget')}`:'')+
   d.waiting.map(w=>`<span data-adm-held>Asked: <span style="${MONO}">${w.amount}</span></span>`+(w.may_decide?btn('byes',`data-desk="${esc(d.key)}" data-id="${esc(w.id)}"`,'Approve')+btn('bno',`data-desk="${esc(d.key)}" data-id="${esc(w.id)}"`,'Deny'):'<span>Waiting for another admin</span>')).join('')+'</div>'; }
 async function draw(force){
  const el=box(); if(!el||(!force&&el.contains(document.activeElement))) return;
  const turn=++began, [ok,v]=await get('/admin'), now=box(); if(!now||turn<painted) return; painted=turn;   /* a late, older answer is dropped */
  const html=!ok?`<p data-adm-note>${esc(v.error)}</p>`:`<h3 style="font-weight:600">People and roles</h3>${v.waiting.map(waiting).join('')}${v.users.map(person).join('')}<h3 style="font-weight:600">Desktops and budgets</h3>${v.desktops.map(desk).join('')}<p data-adm-note>${esc(note)}</p>`;
  if(force||html!==drawn){ const picked=[...now.querySelectorAll('[data-adm-sel],[data-adm-amount]')].map(e=>[e.dataset.admSel?'[data-adm-sel="'+CSS.escape(e.dataset.admSel)+'"]':'[data-adm-amount="'+CSS.escape(e.dataset.admAmount)+'"]',e.value]);
   drawn=html; now.innerHTML=html;
   for(const [q,val] of picked){ const e=now.querySelector(q); if(e&&(e.tagName!=='SELECT'||[...e.options].some(o=>o.value===val))) e.value=val; } /* KEEP PICK: a redraw never changes what a button will do */ } }
 async function post(path,body){ const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}); const o=await r.json();
  note=r.ok?(o.held?'Held. Approve it to apply.':'Done.'):r.status===503?'Nothing changed: the people directory cannot be reached.':'Refused: '+o.error; await draw(true); }
 document.addEventListener('click',e=>{ const b=e.target.closest&&e.target.closest('[data-adm-do]'); if(!b) return; const a=b.dataset.admDo, id=b.dataset.id, d=b.dataset.desk; b.blur();
  if(a==='role') post('/admin/role',{user:id,role:box().querySelector(`[data-adm-sel="${CSS.escape(id)}"]`).value});
  else if(a==='yes'||a==='no') post('/admin/decide',{id,decision:a==='yes'?'approve':'deny'});
  else if(a==='budget'){ const i=box().querySelector(`[data-adm-amount="${CSS.escape(d)}"]`); if(i.value===''){ note='Type a number first.'; draw(true); return; } post('/budget',{desktop:d,amount:Number(i.value)}); }
  else post('/decide',{desktop:d,id,decision:a==='byes'?'approve':'deny'}); });
 (function install(){ const A=APPS.admincenter; if(!A) return setTimeout(install,100);
  A.body=function(){ setTimeout(()=>draw(true),0); return '<div data-adm style="padding:16px;overflow:auto;height:100%;box-sizing:border-box">Loading</div>'; };
  A.mount=function(){ draw(true); }; })();
 /* a person's way in: a button under the live Settings rows, offered only if GET /admin answers */
 let allowed=null;      /* asked once, when Settings is first open: GET /admin costs Keycloak calls per person */
 setInterval(()=>{ const s=document.querySelector('[data-aset]'); if(!s) return;
  if(allowed===null){ allowed=false; get('/admin').then(([ok])=>{ allowed=ok; }).catch(()=>{ allowed=null; }); } let b=s.parentElement.querySelector('[data-adm-open]');
  if(allowed&&!b){ b=document.createElement('button'); b.className='btn o sm'; b.dataset.admOpen='1'; b.textContent='Open Admin center'; b.onclick=()=>open('admincenter'); s.insertAdjacentElement('afterend',b); }
  else if(!allowed&&b) b.remove(); },300);
 setInterval(()=>draw(false),5000);
})();
