/* The Settings window on the staging stack: only what GET /settings says. Replaces the mockup's sample body. */
{
const L={data:null,why:'',busy:false};
const h=v=>String(v).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const row=s=>{ const off=s.can_change&&!L.busy?'':' disabled';
  const opts=s.type==='bool'?[true,false]:s.options;
  const ctl=opts?`<select style="font:inherit" data-live="${h(s.key)}" data-type="${s.type}"${off}>${opts.map(o=>`<option value="${h(o)}"${o===s.value?' selected':''}>${s.type==='bool'?(o?'On':'Off'):h(o)}</option>`).join('')}</select>`:`<span class="mono">${h(s.value)}</span>`;
  return `<div data-row="${h(s.key)}" style="display:flex;gap:16px;justify-content:space-between;align-items:center;padding:8px 0"><div><b style="font-weight:600">${h(s.label)}</b><br><small>${h(s.read_by||'Saved on the server. Nothing reads it yet.')}${s.locked?' Locked by company policy.':''}</small></div>${ctl}</div>`; };
const body=()=>`<div data-live-settings style="padding:20px 26px"><h2 class="h1">Settings</h2><p class="sub">Workspace settings, read from the server. A change applies to every desktop.</p><p role="status" data-why>${h(L.why)}</p>${L.data?L.data.settings.map(row).join(''):'<p>Loading settings.</p>'}</div>`;
const draw=()=>{ const el=st.wins.settings; if(el) el.querySelector('.wc').innerHTML=body(); };
async function load(){ try{ const r=await fetch('/settings',{cache:'no-store'}); if(!r.ok) throw new Error((await r.json()).error||r.status);
    const d=await r.json(); const el=st.wins.settings, stale=el&&!el.querySelector('[data-live-settings] [data-row]');
    if(stale||JSON.stringify(d)!==JSON.stringify(L.data)){ L.data=d; draw(); } }
  catch(e){ L.why='The server could not be read: '+e.message; draw(); } }
APPS.settings.body=function(){ setTimeout(load,0); return body(); };
setInterval(()=>{ if(st.wins.settings&&!L.busy) load(); },3000);
document.addEventListener('change',async e=>{ const s=e.target.closest&&e.target.closest('select[data-live]'); if(!s) return;
  const value=s.dataset.type==='bool'?s.value==='true':s.value; L.busy=true; L.why='Saving.'; draw();
  try{ const r=await fetch('/settings',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({key:s.dataset.live,value})});
    const out=await r.json(); L.why=r.ok?(out.changed?'Saved and recorded in the Work Ledger.':'No change.'):'Not saved: '+out.error; }
  catch(x){ L.why='Not saved: the server did not answer.'; }
  L.busy=false; L.data=null; draw(); load(); });
}
