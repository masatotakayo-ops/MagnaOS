/* People, Groups, Agents, and Meetings, drawn only from GET /team and GET /meetings. The mockup's sample
   people, messages, and meetings are not shown: these windows get new bodies with their own controls
   (data-t), so no handler of the mockup can write into them. */
(function(){
 const MODE=new URLSearchParams(location.search).get('bridge'); if(MODE==='naive') return;
 const DESK=new URLSearchParams(location.search).get('desktop');
 const q=(path,extra)=>{ const u=new URLSearchParams(extra||{}); if(DESK) u.set('desktop',DESK); const s=u.toString(); return s?path+'?'+s:path; };
 const S={team:null,meet:null,down:{},group:null,draft:'',name:'',gname:'',pick:{},busy:0};
 const WIN=['people','groups','agents','meetings','huddles'];
 const openWins=()=>WIN.filter(id=>st.wins[id]);
 const u=t=>'<bdi data-user>'+esc(t)+'</bdi>';   // words a person or an agent wrote: never translated
 const list=(a,none)=>a.length?a.map(u).join(', '):none;
 const mono=v=>'<span class="mono">'+esc(v)+'</span>';
 const when=t=>new Date(t*1000).toISOString().slice(11,16)+' UTC';
 const state=(k,d)=>d?`<p class="lbl" role="status">The service cannot be reached.</p>`:`<p class="lbl" role="status">Reading from the service.</p>`;
 const page=(k,title,inner)=>`<div data-live="${k}" style="padding:16px;overflow:auto;height:100%;box-sizing:border-box" data-keep="${k}"><h2 class="h1">${title}</h2>${inner}</div>`;
 const row=(a,b)=>`<div class="row"><span>${a}</span><span class="lbl">${b}</span></div>`;
 const btn=(t,text,v,o)=>`<button type="button" class="btn${o?' o':''}" data-t="${t}" data-v="${esc(v||'')}">${text}</button>`;

 function peopleBody(){ const T=S.team; if(!T) return page('people','People',state('team',S.down.team));
  return page('people','People',`<p class="sub">Members of the Buzz groups you can see on this desktop.</p>${T.people.map(p=>`<div data-person="${esc(p.id)}">${row('<b>'+u(p.name)+'</b>'+(p.id===T.me?' <span>(you)</span>':''),list(p.groups,'In no group yet'))}</div>`).join('')}`); }
 function agentsBody(){ const T=S.team; if(!T) return page('agents','Agents',state('team',S.down.team));
  return page('agents','Agents',`<p class="sub">Agents and the Buzz groups they are members of.</p>${T.agents.map(a=>`<div data-agent="${esc(a.id)}">${row('<b>'+u(a.name)+'</b>',list(a.groups,'In no group you can see'))}</div>`).join('')}`); }
 function groupsBody(){ const T=S.team; if(!T) return page('groups','Groups',state('team',S.down.team));
  const g=T.groups.find(x=>x.slug===T.group);
  const list=T.groups.map(x=>btn('group',u(x.name),x.slug,!g||x.slug!==g.slug)).join(' ')||'<p>No groups yet.</p>';
  const msgs=T.messages.map(m=>`<div class="card" data-msg="${esc(m.id)}" data-from="${esc(m.from||'')}" style="margin-bottom:8px"><b>${u(m.name)}</b> <span class="pill">${m.kind==='agent'?'Agent':m.kind==='person'?'Person':'Unknown'}</span> <span class="lbl">${mono(when(m.at))}</span><p data-user dir="auto" style="white-space:pre-wrap;overflow-wrap:anywhere">${esc(m.text)}</p><span class="pill ${m.verified?'g':'r'}" data-verified="${m.verified}">${m.verified?'Signature verified':'Signature does not verify'}</span> <span class="lbl">Key <bdi data-user>${mono(m.pubkey.slice(0,16))}</bdi></span></div>`).join('');
  const absent=g?T.agents.filter(a=>!g.members.some(m=>m.id===a.id)):[];
  const main=g?`<h3>${u(g.name)}</h3><p class="sub" data-kind>${g.private?'Private':'Open'} ${esc(g.type)} in Buzz</p>
   <div data-members>${g.members.map(m=>row(u(m.name),m.kind==='agent'?'Agent':'Person')).join('')}</div>
   <p>${absent.map(a=>btn('member','Add '+u(a.name),a.id,1)).join(' ')}</p>
   <div data-msgs>${msgs||'<p>No messages yet.</p>'}</div>
   <form data-t-form="post" style="display:flex;gap:8px"><input class="fi" style="flex:1" data-t-in="draft" value="${esc(S.draft)}" placeholder="Message ${esc(g.name)}, or @Yield Analyst to ask" aria-label="Message" autocomplete="off"><button class="btn"${S.busy?' disabled':''}>Send</button></form>`:'';
  return page('groups','Groups',`${S.down.team?state('team',true):''}<p data-list>${list}</p>${main}
   <form data-t-form="group" style="margin-top:16px"><h3>New group</h3><p class="sub">A private stream in Buzz. An owner or admin approves it in Decide.</p>
    <input class="fi" data-t-in="gname" value="${esc(S.gname)}" placeholder="Group name" aria-label="Group name" autocomplete="off">
    <p>${T.choose.map(p=>`<label class="lbl" style="margin-right:12px"><input type="checkbox" data-t-pick="${esc(p.id)}"${S.pick[p.id]?' checked':''}> ${u(p.name)}</label>`).join('')}</p>
    <p class="lbl">Yield Analyst joins as an agent.</p><button class="btn">Create group</button></form>`); }
 function meetBody(){ const M=S.meet; if(!M) return page('meetings','Meetings',state('meet',S.down.meet));
  const card=r=>`<div class="card" data-room="${esc(r.room)}" style="margin-bottom:10px"><b><bdi data-user>${mono(r.room)}</bdi></b> <span class="pill ${r.live?'g':''}">${r.live?'Running':'Ended'}</span>
   <p data-here>In the room now: ${list(r.here.map(x=>x.name),'<span>nobody</span>')}</p>
   <div data-joins>${r.joins.map(j=>row(u(j.name)+' <span>joined</span>',mono(when(j.at))+' <span>Ledger entry</span> '+mono(j.seq))).join('')}</div>
   ${r.pending.length?'<p class="lbl" data-waiting>Asked to join, waiting for the agent</p>':''}${r.live&&!r.pending.length&&!r.here.length?btn('invite','Invite Yield Analyst',r.room):''}</div>`;
  return page('meetings','Meetings',`${S.down.meet?state('meet',true):''}<form data-t-form="meet" style="display:flex;gap:8px;margin-bottom:12px"><input class="fi" data-t-in="name" value="${esc(S.name)}" placeholder="Meeting name" aria-label="Meeting name" autocomplete="off"><button class="btn">Start meeting</button></form>
   <p class="lbl">Sound and video for people are not connected yet. Agents join through LiveKit.</p>${M.rooms.map(card).join('')||'<p>No meetings yet.</p>'}`); }

 function redraw(){ for(const id of openWins()){ const el=st.wins[id], a=document.activeElement, k=a&&el.contains(a)&&a.dataset.tIn, pos=k&&a.selectionStart;
   upd(id); if(k){ const n=el.querySelector('[data-t-in="'+k+'"]'); if(n){ n.focus(); try{ n.setSelectionRange(pos,pos); }catch(e){} } } } }
 let last={}, busy=Promise.resolve();
 async function read(key,path){ try{ const r=await fetch(path); if(!r.ok) throw new Error(r.status); const d=await r.json(); S[key]=d; S.down[key]=false; }
   catch(e){ S.down[key]=true; S[key]=null; } }          // nothing old is shown as if it were current
 function pull(){ return busy=busy.then(async()=>{ const w=openWins(); if(!w.length) return;
   if(w.some(i=>i==='people'||i==='groups'||i==='agents')) await read('team',q('/team',S.group?{group:S.group}:null));
   if(w.includes('meetings')||w.includes('huddles')) await read('meet',q('/meetings'));
   const now=JSON.stringify([S.team,S.meet,S.down,w]); if(now!==last.v){ last.v=now; redraw(); } }); }
 async function send(path,body){ S.busy++;
  try{ const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(DESK?Object.assign({desktop:DESK},body):body)});
   const out=await r.json(); if(!r.ok) toast('AURORA refused',out.error,{server:true,quiet:true}); else toast('AURORA',out.said||(out.held?'Waits in Decide as '+out.held:'Done'),{server:true,quiet:true}); return r.ok;
  }catch(e){ toast('AURORA','The service cannot be reached.',{server:true,quiet:true}); return false; }
  finally{ S.busy--; last={}; await pull(); if(window.SLICE) SLICE.pull(); } }

 document.addEventListener('click',e=>{ const t=e.target.closest&&e.target.closest('[data-t]'); if(!t) return; e.stopPropagation(); e.preventDefault();
  const {t:what,v}=t.dataset;
  if(what==='group'){ S.group=v; S.draft=''; last={}; pull(); }
  else if(what==='member') send('/team/member',{group:S.team.group,agent:v});
  else if(what==='invite') send('/meeting/invite',{room:v}); },true);
 document.addEventListener('input',e=>{ const d=e.target.dataset||{}; if(d.tIn){ e.stopPropagation(); S[d.tIn]=e.target.value; } if(d.tPick) S.pick[d.tPick]=e.target.checked; },true);
 document.addEventListener('keydown',e=>{ if(e.target.dataset&&e.target.dataset.tIn) e.stopPropagation(); },true);
 document.addEventListener('submit',async e=>{ const f=e.target.dataset&&e.target.dataset.tForm; if(!f) return; e.stopPropagation(); e.preventDefault();
  if(f==='post'&&S.draft.trim()){ const text=S.draft; S.draft=''; if(!await send('/team/post',{group:S.team.group,text})){ S.draft=text; redraw(); } }
  if(f==='group'&&S.gname.trim()){ if(await send('/team/group',{name:S.gname,people:Object.keys(S.pick).filter(k=>S.pick[k])})){ S.gname=''; S.pick={}; redraw(); } }
  if(f==='meet'&&S.name.trim()){ if(await send('/meeting/start',{name:S.name})){ S.name=''; redraw(); } } },true);

 setTimeout(()=>{
  for(const [id,body] of [['people',peopleBody],['groups',groupsBody],['agents',agentsBody],['meetings',meetBody],['huddles',meetBody]]) if(APPS[id]) Object.assign(APPS[id],{body,mount:null});
  redraw(); setInterval(pull,1500); pull();
 },650);
})();
