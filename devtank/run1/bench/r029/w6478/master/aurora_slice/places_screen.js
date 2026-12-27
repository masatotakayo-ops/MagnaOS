/* Inbox, Calendar, and Files windows: every row comes from GET /inbox, /calendar, or /files. The bodies
   carry their own data-pl attributes, so no sample handler or timer of the mockup can write into them.
   A call that fails empties the window: nothing old is shown as current. */
(function(){
 const MONO="font-family:'DM Mono',monospace;font-weight:500", T='font-family:Inter,sans-serif;font-weight:500';
 const DESK=new URLSearchParams(location.search).get('desktop');
 const at=(path,q)=>{ const s=new URLSearchParams(q||{}); if(DESK) s.set('desktop',DESK); const t=s.toString(); return t?path+'?'+t:path; };
 const call=async(path,body,q)=>{ try{ const r=await fetch(body?path:at(path,q),body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(DESK?Object.assign({desktop:DESK},body):body),signal:AbortSignal.timeout(20000)}:{signal:AbortSignal.timeout(path==='/inbox'?18000:6000)});
   const v=await r.json(); return r.ok?{v}:{err:v.error||'The service refused.'}; }catch(e){ return {err:'The service cannot be reached.'}; } };
 const S={files:{project:'',path:''},calendar:{picked:{},slots:null,note:''},inbox:{open:null}}, SHOWN={};
 const box=app=>document.querySelector(`[data-pl="${app}"]`);
 const when=t=>t?new Date(t*1000).toLocaleString('en-GB',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'}):'';
 const mono=t=>`<span style="${MONO}">${esc(t)}</span>`;
 const btn=(attrs,label)=>`<button class="btn o" type="button" style="font-family:Inter,sans-serif;font-weight:600" ${attrs}>${label}</button>`;
 const card=(attrs,html)=>`<div class="card" ${attrs} style="margin-bottom:8px;${T}">${html}</div>`;
 const u=t=>`<bdi data-user>${esc(t)}</bdi>`;   // words a person or an agent wrote: never translated
 const HEAD=[/^(Start the worker:|Send to|Worker asks:|The worker wants to use:)( )([\s\S]*)()$/,/^(Make the private group) ()([\s\S]*?)( in Buzz with \d+ members)$/,/^(Set up the group) ()([\s\S]*?)( in Buzz with \d+ members)$/];
 /* a held decision's title: AURORA's words stay one sentence for the translator, the written part is marked */
 const title=t=>{ for(const re of HEAD){ const m=String(t).match(re); if(m) return m[4]?`<span>${m[1]}</span> ${u(m[3])} <span>${esc(m[4].trim())}</span>`:`<span>${m[1]}</span> ${u(m[3])}`; }
   let m=String(t).match(/^([\s\S]+?) asks to post in ([\s\S]+)$/); if(m) return `${u(m[1])} <span>asks to post in</span> ${u(m[2])}`;
   m=String(t).match(/^Add ([\s\S]+?) to the group ([\s\S]+)$/); if(m) return `<span>Add</span> ${u(m[1])} <span>to the group</span> ${u(m[2])}`;
   return `<span>${esc(t)}</span>`; };
 /* AURORA's own titles (a join, another person's busy time) stay translatable; the rest was written */
 const booking=e=>e.source==='meeting'&&e.title.startsWith('Joined meeting ')?'<span>Joined meeting</span> '+u(e.title.slice(15)):e.standin&&!e.mine&&e.title==='Busy'?'<span>Busy</span>':u(e.title);
 const srcs=l=>`<p data-pl-sources style="${T};font-size:12px">${l.map(s=>`<span class="pill" data-pl-source="${esc(s.name)}">${esc(s.name)}: ${s.live?'live':'stand-in'}, ${esc(s.state)}</span>`).join(' ')}</p>`;
 const frame=(title,html)=>`<div style="padding:18px 22px;overflow:auto;height:100%;box-sizing:border-box;${T}"><h2 style="font-family:Inter,sans-serif;font-weight:600;margin:0 0 8px">${title}</h2>${html}</div>`;
 const VIEW={
  inbox(v){ return frame('Inbox',srcs(v.sources)+`<p>Sorted by ${esc(v.sorted_by)}.</p>`+(v.items.map((m,i)=>card(`data-pl-item="${esc(m.source)}"`,
    `<b style="font-weight:600;overflow-wrap:anywhere">${m.source==='decide'?title(m.subject):u(m.subject)}</b><br><span style="overflow-wrap:anywhere">${m.from==='AURORA'?'AURORA':u(m.from)}, ${m.standin?u(m.source)+' <span>(stand-in)</span>':'<span>'+esc(m.source==='buzz'?'Buzz':m.source==='decide'?'Decide':m.source)+'</span>'} ${mono(when(m.at))}</span> <span class="pill">${esc(m.why)}</span>`+
    `<p style="white-space:pre-wrap;overflow-wrap:anywhere">${m.source==='decide'&&/^(Stopped by budget|Budget set to)/.test(m.body)?esc(m.body):u(m.body)}</p>`+(m.source==='decide'?btn('data-live-open="decide"','Open Decide'):''))).join('')||'<p data-pl-empty>Nothing here.</p>')); },
  calendar(v){ const c=S.calendar, names={}; v.people.forEach(p=>names[p.key]=p.name);
   const day=new Date(); day.setDate(day.getDate()+1); const tomorrow=day.toLocaleDateString('en-CA');
   return frame('Calendar',srcs(v.sources)+card('data-pl-finder',`<b style="font-weight:600">Find a time</b><br>
    ${v.people.filter(p=>p.key!==v.me).map(p=>`<label style="margin-right:10px"><input type="checkbox" data-pl-who="${esc(p.key)}"${c.picked[p.key]?' checked':''}> ${p.name.endsWith(' (agent)')?u(p.name.slice(0,-8))+' <span>(agent)</span>':u(p.name)}</label>`).join('')}<br>
    <label>Title <input data-pl-title value="${esc(c.title||'')}" style="${T}"></label> <label>Date <input type="date" data-pl-day value="${esc(c.day||tomorrow)}" style="${MONO}"></label>
    <label>Minutes <input type="number" data-pl-min value="${esc(String(c.min||30))}" style="${MONO};width:70px"></label> ${btn('data-pl-find','Find a time')}
    <div data-pl-slots>${c.slots?(c.slots.slots.map(s=>btn(`data-pl-book="${s.start},${s.end}"`,mono(when(s.start)))).join(' ')||'<p>No free time that day.</p>')+(c.slots.no_calendar?`<p>${mono(c.slots.no_calendar)} invited with no connected calendar, counted as free.</p>`:''):''}</div>
    <p data-pl-note>${esc(c.note)}</p>`)+(v.events.map(e=>card(`data-pl-item="${esc(e.source)}"`,`<b style="font-weight:600;overflow-wrap:anywhere">${booking(e)}</b><br>${mono(when(e.start)+(e.end?' to '+when(e.end):''))} <span class="pill">${esc(e.source)}</span> ${e.standin?'<span>(stand-in)</span>':''} ${e.who?u(e.who):(e.people||[]).map(k=>names[k]?u(names[k].replace(/ \(agent\)$/,'')):'<span>You</span>').join(', ')}`)).join('')||'<p data-pl-empty>No events.</p>')); },
  files(v){ const parts=v.path?v.path.split('/'):[];
   return frame('Files',srcs([v.source])+`<p>${v.projects.map(n=>btn(`data-pl-project="${esc(n)}"`,`<bdi data-user>${mono(n)}</bdi>`)).join(' ')}</p>
    <p>${btn('data-pl-path=""',`<bdi data-user>${mono(v.project)}</bdi>`)} ${parts.map((n,i)=>' &rsaquo; '+btn(`data-pl-path="${esc(parts.slice(0,i+1).join('/'))}"`,`<bdi data-user>${mono(n)}</bdi>`)).join('')}</p>`+
    (v.text!==null?`<pre data-pl-text data-user style="${MONO};white-space:pre-wrap">${esc(v.text)}</pre>${v.cut?'<p>Only the start of this file is shown.</p>':''}`
     :(v.entries.map(e=>card(`data-pl-item="file"`,btn(`data-pl-path="${esc(parts.concat(e.name).join('/'))}"`,`<bdi data-user>${mono(e.name)}</bdi>`)+' '+(e.folder?'Folder':mono(e.size+' B'))+' '+mono(when(e.modified)))).join('')||'<p data-pl-empty>This folder is empty.</p>')+
       (v.blocked?`<p data-pl-blocked>${mono(v.blocked)} link(s) leading out of the project are hidden.</p>`:'')+
       card('data-pl-new',`<label>New file name <input data-pl-name style="${MONO}"></label><br><textarea data-pl-content aria-label="Text" style="${MONO};width:100%"></textarea><br>${btn('data-pl-save','Save file')} <span data-pl-note>${esc(S.files.note||'')}</span>`))); }};
 const BUSY={};
 async function draw(app,force){
  if(!force&&BUSY[app]) return;       /* a service that hangs must not collect requests */
  let el=box(app); if(!el) return;
  const a=document.activeElement; if(!force&&el.contains(a)&&/INPUT|TEXTAREA/.test(a.tagName)) return;
  BUSY[app]=true; const got=await call('/'+app,null,app==='files'?S.files:null); BUSY[app]=false; el=box(app); if(!el) return;
  const html=got.err?frame(app[0].toUpperCase()+app.slice(1),`<p data-pl-down role="status">${esc(got.err)}</p>`+(app==='files'&&S.files.path?btn('data-pl-path=""','Back to the start'):'')):VIEW[app](got.v);
  if(SHOWN[app]!==html||!el.firstElementChild){ if(!force&&el.querySelector('[data-pl-content]')&&el.querySelector('[data-pl-content]').value) return; el.innerHTML=html; SHOWN[app]=html; } }
 /* the mockup makes these three apps inside its own timers, so they are replaced after those have run */
 setTimeout(()=>['inbox','calendar','files'].forEach(app=>{
  APPS[app].body=()=>{ setTimeout(()=>draw(app,true),0); return `<div data-pl="${app}" data-live="${app}" style="height:100%">Reading from the service.</div>`; };
  APPS[app].mount=()=>draw(app,true);
  setInterval(()=>draw(app,false),3000); }),700);
 /* Projects, the Activity views (Live, Scheduled, Improved), and Search held only the mockup's sample rows.
    No sample is kept in either language: Projects lists the server's project homes, the rest say what is missing. */
 const NONE={wall:['Live','Live worker screens are not connected yet. Running jobs are listed in Work.'],
  flows:['Scheduled','Scheduled jobs are not connected yet.'],evolve:['Improved','Improvements are not connected yet.']};
 const quiet=(app,name,text)=>`<div data-live="${app}" data-none style="height:100%">${frame(name,`<p role="status">${text}</p>`)}</div>`;
 async function projects(){ const got=await call('/files'); const el=box('projects'); if(!el) return;
  const html=got.err?frame('Projects',`<p data-pl-down role="status">${esc(got.err)}</p>`):frame('Projects',srcs([got.v.source])+got.v.projects.map(n=>card('data-pl-item="project"',`<bdi data-user>${mono(n)}</bdi>`)).join('')+
    '<p>Sealed containers for projects are not connected yet.</p>'+btn('data-live-open="files"','Open Files'));
  if(SHOWN.projects!==html||!el.firstElementChild){ el.innerHTML=html; SHOWN.projects=html; } }
 setTimeout(()=>{
  const bare={name:'Ask AURORA',title:'Ask AURORA',full:0};
  for(const [id,[name,text]] of Object.entries(NONE)) if(APPS[id]) Object.assign(APPS[id],bare,{body:()=>quiet(id,name,text),mount:null});
  Object.assign(APPS.projects,bare,{body:()=>{ setTimeout(projects,0); return '<div data-pl="projects" data-live="projects" style="height:100%">Reading from the service.</div>'; },mount:projects});
  setInterval(projects,3000);
  const s=document.getElementById('en-srch'); if(!s) return;
  s.querySelectorAll('.en-stabs,.en-sres,.en-sfoot,.en-scmd').forEach(x=>x.style.display='none');
  const i=s.querySelector('#en-sin'); i.disabled=true; i.placeholder='Search is not connected'; i.setAttribute('aria-label','Search is not connected'); i.style.minWidth='0';
  const p=document.createElement('p'); p.setAttribute('role','status'); p.style.cssText='margin:0;padding:16px 20px;font-family:Inter,sans-serif;font-weight:500';
  p.textContent='Search across messages, files, and jobs is not connected yet. Nothing is searched.'; const box=s.querySelector('.en-sbox'); box.dataset.live='search'; box.appendChild(p); },700);
 document.addEventListener('click',async e=>{ const b=e.target.closest&&e.target.closest('[data-pl-project],[data-pl-path],[data-pl-save],[data-pl-find],[data-pl-book]'); if(!b||!b.closest('[data-pl]')) return;
  e.stopPropagation(); const d=b.dataset, root=b.closest('[data-pl]'), val=s=>root.querySelector(s).value, c=S.calendar;
  if(d.plProject!==undefined||d.plPath!==undefined){ S.files={project:d.plProject!==undefined?d.plProject:S.files.project,path:d.plProject!==undefined?'':d.plPath}; return draw('files',true); }
  if(d.plSave!==undefined){ const name=val('[data-pl-name]').trim(), v=S.files;
   const got=await call('/files',{project:v.project||'home',path:v.path?v.path+'/'+name:name,content:val('[data-pl-content]')});
   if(got.err){ root.querySelector('[data-pl-note]').textContent='Refused: '+got.err; return; } v.note='Saved.'; return draw('files',true); }
  c.title=val('[data-pl-title]'); c.day=val('[data-pl-day]'); c.min=Number(val('[data-pl-min]'));
  c.picked={}; root.querySelectorAll('[data-pl-who]:checked').forEach(x=>c.picked[x.dataset.plWho]=1); const people=Object.keys(c.picked);
  if(d.plFind!==undefined){ const got=await call('/calendar/find',{people,minutes:c.min,start:new Date(c.day+'T09:00').getTime()/1000,end:new Date(c.day+'T17:30').getTime()/1000});
   c.slots=got.v||null; c.note=got.err?'Refused: '+got.err:''; return draw('calendar',true); }
  const [start,end]=d.plBook.split(',').map(Number);
  const got=await call('/calendar',{title:c.title,people,start,end}); c.note=got.err?'Refused: '+got.err:'Booked.'; if(!got.err) c.slots=null; draw('calendar',true); },true);
})();
