/* Settings window: every row comes from GET /settings and every change goes to POST /settings.
   It replaces the mockup's sample rows. Appended after bridge.js, inside the page's own block. */
(function(){
 const MONO="font-family:'DM Mono',monospace;font-weight:500";
 let note='';
 const box=()=>document.querySelector('[data-aset]');
 const shown=(r,o)=>r.type==='bool'?(o?'On':'Off'):r.key==='sys.model'&&!o?'Server default ('+r.default_name+')':String(o);
 function control(r){
  const off=r.may_change?'':' disabled';
  const opts=r.type==='bool'?[false,true]:r.options;
  if(!opts) return `<input type="number" data-aset-key="${r.key}" data-type="${r.type}" value="${esc(String(r.value))}" style="${MONO}"${off}>`;
  return `<select data-aset-key="${r.key}" data-type="${r.type}" style="${MONO}"${off}>${opts.map(o=>`<option value="${esc(String(o))}"${r.key==='sys.model'&&o?' data-user':''}${o===r.value?' selected':''}>${esc(shown(r,o))}</option>`).join('')}</select>`; }
 async function draw(force){
  const el=box(); if(!el||(!force&&el.contains(document.activeElement))) return;
  const res=await fetch('/settings'); const v=await res.json(), now=box(); if(!now) return;
  if(!res.ok){ now.textContent=v.error; return; }
  now.innerHTML=`<h3 style="font-weight:600">Workspace settings</h3>`+
   v.rows.map(r=>`<div class="card" data-aset-row="${r.key}" style="display:flex;justify-content:space-between;gap:12px"><b style="font-weight:600">${esc(r.label)}</b>${control(r)}</div>`).join('')+
   `<p data-aset-note style="font-weight:500">${esc(note)}</p><p style="font-weight:500">Settings not connected yet: <span style="${MONO}">${v.not_connected}</span></p>`; }
 APPS.settings.body=function(){ setTimeout(()=>draw(true),0); return '<div data-aset>Loading</div>'; };
 APPS.settings.mount=function(){ draw(true); };
 document.addEventListener('change',async e=>{ const s=e.target.closest&&e.target.closest('[data-aset-key]'); if(!s) return;
  const t=s.dataset.type, value=t==='bool'?s.value==='true':t==='int'?Number(s.value):s.value;
  s.blur();
  const res=await fetch('/settings',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({key:s.dataset.asetKey,value})});
  const out=await res.json(); note=res.ok?(out.changed?'Saved.':'No change.'):'Refused: '+out.error; draw(true); });
 setInterval(()=>draw(false),2000);          /* a change made elsewhere shows here with no reload */
})();
