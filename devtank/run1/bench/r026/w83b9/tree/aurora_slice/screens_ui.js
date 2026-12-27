/* Inbox, Calendar, and Files: drawn from GET /screen/<name> and nothing else. */
(function(){
 const DESK=new URLSearchParams(location.search).get('desktop');
 const MONO="font-family:'DM Mono',monospace;font-weight:400";
 const MONTHS=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
 const TITLE={inbox:'Inbox',calendar:'Calendar',files:'Files'};
 const LAST={}, DOWN={}; let path='';
 const mono=t=>`<span style="${MONO}">${esc(t)}</span>`;
 const when=s=>{ const d=new Date(s*1000), two=n=>String(n).padStart(2,'0'); return d.getDate()+' '+MONTHS[d.getMonth()]+' '+two(d.getHours())+':'+two(d.getMinutes()); };
 const size=n=>n==null?'':n<1024?n+' B':n<1048576?Math.round(n/1024)+' KB':(n/1048576).toFixed(1)+' MB';
 const STATE={live:'Live',partial:'Partly live',standin:'Stand-in',off:'Not connected'};
 const row=(n,r,label)=>`<div class="card" data-scr-row="${esc(r.id)}" data-source="${esc(r.source)}" style="margin-bottom:8px;overflow-wrap:anywhere"><span class="lbl">${esc(label)}${n==='files'?'':', '+mono(r.id.slice(0,8))}${r.at?', '+mono(when(r.at)):''}${r.size!=null?', '+mono(size(r.size)):''}</span><br>${r.folder?`<button class="btn o" type="button" data-scr-dir="${esc(r.id)}">${esc(r.title)}</button>`:`<b style="font-weight:600">${esc(r.title)}</b>`}${r.text?`<p style="white-space:pre-wrap">${esc(r.text)}</p>`:''}${r.source==='decide'?'<button class="btn o" type="button" data-live-open="decide">Open Decide</button>':''}</div>`;
 function body(n){ const v=LAST[n];
  /* on a phone the window is narrow (about 170 px): everything inside may wrap */
  let h=`<div data-scr="${n}" style="padding:16px;overflow:auto;height:100%;box-sizing:border-box"><style>[data-scr] *{min-width:0;max-width:100%;white-space:normal;overflow-wrap:anywhere}[data-scr] .btn{height:auto}</style><h2 class="h1">${TITLE[n]}</h2>`;
  if(DOWN[n]||!v) return h+`<p class="lbl" role="status">${esc(DOWN[n]||'Reading from the service.')}</p></div>`;
  const label=k=>v.sources.find(s=>s.name===k).label;
  if(v.sorting) h+=`<p class="sub">${esc(v.sorting)}</p>`;
  if(v.find_a_time) h+=`<p class="sub">${esc(v.find_a_time)}</p>`;
  if(n==='files'&&v.path) h+=`<p><button class="btn o" type="button" data-scr-dir="${esc(v.path.split('/').slice(0,-1).join('/'))}">Up</button> ${mono(v.path.split('/').join(' > '))}</p>`;
  h+=v.rows.map(r=>row(n,r,label(r.source))).join('')||'<div class="kempty">Nothing here yet</div>';
  h+='<div class="nh" style="margin-top:14px">Sources</div>'+v.sources.map(s=>`<div class="row" data-scr-source="${s.name}" data-state="${s.state}"><span>${esc(s.label)}${s.why?`<br><span class="lbl">${esc(s.why)}</span>`:''}</span><span class="lbl">${STATE[s.state]}</span></div>`).join('');
  return h+'</div>'; }
 async function pull(n){
  const q=new URLSearchParams(); if(DESK) q.set('desktop',DESK); if(n==='files'&&path) q.set('path',path);
  const was=JSON.stringify([LAST[n],DOWN[n]]);
  try{ const r=await fetch('/screen/'+n+'?'+q), v=await r.json();
   if(r.ok){ LAST[n]=v; DOWN[n]=''; } else { delete LAST[n]; DOWN[n]='Refused: '+v.error; } }
  catch(e){ delete LAST[n]; DOWN[n]='The service cannot be reached.'; }
  if(was!==JSON.stringify([LAST[n],DOWN[n]])&&st.wins[n]) upd(n); }
 document.addEventListener('click',e=>{ const t=e.target.closest&&e.target.closest('[data-scr-dir]'); if(!t) return;
  e.stopPropagation(); path=t.dataset.scrDir; pull('files'); },true);
 /* after the mockup's own modules have registered their windows */
 setTimeout(()=>{ for(const n of Object.keys(TITLE)){
   Object.assign(APPS[n],{name:TITLE[n],title:TITLE[n],sub:'',body:()=>body(n),mount:()=>pull(n)}); if(st.wins[n]) upd(n); }
  setInterval(()=>{ for(const n of Object.keys(TITLE)) if(st.wins[n]) pull(n); },2000); },700);
})();
