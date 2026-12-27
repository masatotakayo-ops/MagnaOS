/* Inbox, Calendar, and Files are drawn from GET /comms/... and nothing else. The mockup's sample mail,
   meetings, and project files are never used by these three windows. The mockup file is not edited. */
(function(){
 const DESK=new URLSearchParams(location.search).get('desktop'), APPN=['inbox','calendar','files'];
 const url=(p,q)=>{ const u=new URLSearchParams(q||{}); if(DESK) u.set('desktop',DESK); return '/comms/'+p+'?'+u; };
 const DATA={}, WHY={}, DRAFT={}; let SEL=null, DIR='', OPEN=null;
 const e=s=>esc(String(s==null?'':s)), when=t=>new Date(t*1000).toISOString().slice(0,16).replace('T',' ');
 const get=async(p,q)=>{ const r=await fetch(url(p,q),{signal:AbortSignal.timeout(8000)}), o=await r.json();   /* a stopped server can hang, not refuse */ if(!r.ok) throw new Error(o.error); return o; };
 const post=async(p,body)=>{ let r,o; try{ r=await fetch('/comms/'+p,{method:'POST',signal:AbortSignal.timeout(30000),headers:{'Content-Type':'application/json'},body:JSON.stringify(DESK?Object.assign({desktop:DESK},body):body)}); o=await r.json(); }
   catch(x){ toast('AURORA did not answer','Look again before you repeat it.',{quiet:true}); return null; }
   if(!r.ok){ toast('AURORA refused',o.error,{quiet:true}); return null; }
   if(o.held) toast('Waiting in Decide',o.held+' needs a yes before anything happens.',{quiet:true,icon:'decide'});
   await load(true); window.SLICE&&SLICE.pull(); return o; };
 const note=id=>WHY[id]?`<p class="lbl" role="status" data-cm-down>This window cannot reach its service. ${e(WHY[id])}</p>`:!DATA[id]?'<p class="lbl" role="status">Reading from the service.</p>':'';
 const tag=t=>`<p class="lbl" data-cm-standin>${e(t)}</p>`;
 const wrap=(id,h)=>`<div data-cm="${id}" style="padding:16px;overflow:auto;height:100%;box-sizing:border-box">${note(id)}${h}</div>`;
 const field=(k,label,type)=>`<label class="lbl" style="display:grid;gap:2px">${label}<input class="inp" type="${type||'text'}" data-cm-in="${k}" value="${e(DRAFT[k]||'')}"></label>`;
 const card=h=>`<div class="card" style="margin-bottom:10px">${h}</div>`, none=t=>`<div class="kempty">${t}</div>`;

 function inboxBody(){ const D=DATA.inbox; if(!D||WHY.inbox) return wrap('inbox','');
  const mail=D.mail.slice().reverse().map(m=>card(`<span class="lbl">${e(m.source)}, from ${e(m.from)}, <span class="mono">${when(m.at)}</span></span><br><b>${e(m.subject)}</b><p style="white-space:pre-wrap;overflow-wrap:anywhere">${e(m.body)}</p>
    ${D.sent.filter(s=>s.re===m.id).map(s=>`<p class="lbl" data-cm-sent>Reply sent by ${e(s.by)} <span class="mono">${when(s.at)}</span>: ${e(s.body)}</p>`).join('')}
    ${SEL===m.id?field('reply','Your reply to '+e(m.address))+`<button class="btn" type="button" data-cm-send="${e(m.id)}">Send after approval</button>`:`<button class="btn o" type="button" data-cm-sel="${e(m.id)}">Reply</button>`}`)).join('');
  return wrap('inbox',`<h2 class="h1">Inbox</h2>${tag(D.connector)}
   <div class="nh">Waiting on you <span class="mono">${D.waiting.length}</span></div>${D.waiting.map(w=>card(`<span class="mono">${e(w.id)}</span> ${e(w.title)} <button class="btn o" type="button" data-live-open="decide">Decide</button>`)).join('')||none('Nothing waits on you')}
   <div class="nh">Mail and chat <span class="mono">${D.mail.length}</span></div>${mail||none('No messages have arrived')}
   <div class="nh">${e(D.group)} on Buzz <span class="mono">${D.chat.length}</span></div>${D.chat_down?`<p class="lbl" role="status" data-cm-chatdown>${e(D.chat_down)}</p>`:D.chat.slice().reverse().map(c=>card(`<span class="lbl">${e(c.from)}</span><p style="white-space:pre-wrap;overflow-wrap:anywhere">${e(c.text)}</p>`)).join('')||none('No group messages')}`); }

 function calendarBody(){ const D=DATA.calendar; if(!D||WHY.calendar) return wrap('calendar','');
  const rows=D.events.map(v=>card(`<span class="mono">${e(v.start.replace('T',' '))}</span> to <span class="mono">${e(v.end.replace('T',' '))}</span><br><b>${e(v.title)}</b> <button class="btn o" type="button" data-cm-unbook="${e(v.id)}">Remove</button>`)).join('');
  return wrap('calendar',`<h2 class="h1">Calendar</h2>${tag(D.connector+'. No invitations are sent.')}
   <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:end;margin-bottom:12px">${field('title','Title')}${field('start','Starts','datetime-local')}${field('end','Ends','datetime-local')}<button class="btn" type="button" data-cm-book>Add event</button></div>
   ${rows||none('No events yet')}`); }

 const join=n=>DIR?DIR+'/'+n:n;
 function filesBody(){ const D=DATA.files; if(!D||WHY.files) return wrap('files','');
  const rows=D.entries.map(f=>`<div class="pj-fr" role="row" data-cm-row="${e(f.name)}" style="display:flex;gap:10px;align-items:center;padding:6px 0"><button class="btn o" type="button" data-cm-${f.kind==='dir'?'dir':'file'}="${e(f.name)}">${e(f.name)}</button><span class="lbl">${f.kind==='dir'?'Folder':f.link?'Link':'<span class="mono">'+f.size+'</span> bytes'}</span><span class="lbl mono" style="margin-left:auto">${when(f.mtime)}</span><button class="btn o" type="button" data-cm-del="${e(f.name)}">Delete</button></div>`).join('');
  return wrap('files',`<h2 class="h1">Files</h2>${tag(D.connector)}
   <p class="lbl">${DIR?'<button class="btn o" type="button" data-cm-up>Up</button> Folder '+e(DIR.split('/').join(' › ')):'Top folder of this desktop'}</p>
   <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:end;margin-bottom:12px">${field('folder','New folder name')}<button class="btn o" type="button" data-cm-mkdir>Make folder</button>
   <label class="btn" style="cursor:pointer">Upload a file<input type="file" data-cm-upload hidden></label></div>
   ${rows||none('This folder is empty')}${OPEN?card(`<b>${e(OPEN.path.split('/').join(' › '))}</b><pre class="mono" data-cm-text style="white-space:pre-wrap">${OPEN.text===null?'This file is not text.':e(OPEN.text)}</pre>`):''}`); }

 const open_=()=>APPN.filter(id=>st.wins[id]);
 let last={};
 function draw(id){ if(!st.wins[id]) return; const a=document.activeElement, k=a&&a.dataset&&a.dataset.cmIn; upd(id);
  if(k){ const n=st.wins[id].querySelector(`[data-cm-in="${k}"]`); if(n) n.focus(); } }
 async function load(force){ for(const id of open_()){
   let got=null, why='';
   try{ got=await get(id,id==='files'&&DIR?{path:DIR}:{}); }catch(x){ why=x instanceof TypeError||x.name==='TimeoutError'?'The server did not answer.':x.message; }
   if(!st.wins[id]) continue;                  /* closed while we were reading */
   const mark=JSON.stringify([got,why,OPEN&&OPEN.path,SEL,DIR]);
   if(why){ delete DATA[id]; DATA[id]=null; } else DATA[id]=got;   /* never old rows under a failed read */
   WHY[id]=why;
   if(force||last[id]!==mark||!st.wins[id].querySelector(`[data-cm="${id}"]`)){ last[id]=mark; draw(id); } } }

 async function upload(f){ if(f.size>49152){ toast('Too large','A file here is at most 48 KB.',{quiet:true}); return; }
  const b=new Uint8Array(await f.arrayBuffer()); let s=''; for(const c of b) s+=String.fromCharCode(c);
  await post('write',{path:join(f.name),data:btoa(s)}); }

 setTimeout(()=>{
  Object.assign(APPS.inbox,{name:'Inbox',title:'Inbox',sub:'Mail, chat, and what waits on you',body:inboxBody,mount:null});
  Object.assign(APPS.calendar,{name:'Calendar',title:'Calendar',sub:'Events on this desktop',body:calendarBody,mount:null});
  Object.assign(APPS.files,{name:'Files',title:'Files',sub:'Files on this desktop',body:filesBody,mount:null});
  document.addEventListener('input',ev=>{ const k=ev.target.dataset&&ev.target.dataset.cmIn; if(k) DRAFT[k]=ev.target.value; },true);
  document.addEventListener('change',ev=>{ const t=ev.target; if(t.dataset&&t.dataset.cmUpload!==undefined&&t.files[0]){ upload(t.files[0]); t.value=''; } },true);
  document.addEventListener('click',async ev=>{ const t=ev.target.closest&&ev.target.closest('[data-cm] button'); if(!t||t.dataset.liveOpen) return;
   const d=t.dataset; ev.stopPropagation(); ev.preventDefault();
   if(d.cmSel){ SEL=d.cmSel; DRAFT.reply=''; await load(true); }
   else if(d.cmSend){ if(await post('reply',{id:d.cmSend,text:DRAFT.reply||''})){ SEL=null; DRAFT.reply=''; await load(true); } }
   else if(d.cmBook!==undefined){ if(await post('event',{title:DRAFT.title||'',start:DRAFT.start||'',end:DRAFT.end||''})){ DRAFT.title=''; await load(true); } }
   else if(d.cmUnbook) await post('event/remove',{id:d.cmUnbook});
   else if(d.cmDir!==undefined){ DIR=join(d.cmDir); OPEN=null; delete DATA.files; await load(true); }
   else if(d.cmUp!==undefined){ DIR=DIR.split('/').slice(0,-1).join('/'); OPEN=null; await load(true); }
   else if(d.cmFile!==undefined){ try{ OPEN=await get('file',{path:join(d.cmFile)}); }catch(x){ toast('AURORA refused',x.message,{quiet:true}); OPEN=null; } await load(true); }
   else if(d.cmDel!==undefined) await post('remove',{path:join(d.cmDel)});
   else if(d.cmMkdir!==undefined){ if(await post('mkdir',{path:join(DRAFT.folder||'')})){ DRAFT.folder=''; await load(true); } }
  },true);
  let busy=false; setInterval(async()=>{ if(busy||!open_().length) return; busy=true; try{ await load(); }finally{ busy=false; } },1500);
  open_().forEach(draw);
 },700);
})();
