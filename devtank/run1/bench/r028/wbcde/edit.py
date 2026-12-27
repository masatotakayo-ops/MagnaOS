import sys
def sub(f, old, new, n=1):
    s = open(f, encoding="utf-8").read()
    assert s.count(old) == n, (f, old, s.count(old))
    open(f, "w", encoding="utf-8").write(s.replace(old, new))
P = "tree/aurora_slice/places_screen.js"
sub(P, " const srcs=l=>", " const u=t=>`<bdi data-user>${esc(t)}</bdi>`;   // words a person or an agent wrote: never translated\n"
 " const HEAD=[/^(Start the worker:|Send to|Worker asks:|The worker wants to use:)( )([\\s\\S]*)()$/,/^(Make the private group) ()([\\s\\S]*?)( in Buzz with \\d+ members)$/,/^(Set up the group) ()([\\s\\S]*?)( in Buzz with \\d+ members)$/];\n"
 " /* a held decision's title: AURORA's words stay one sentence for the translator, the written part is marked */\n"
 " const title=t=>{ for(const re of HEAD){ const m=String(t).match(re); if(m) return m[4]?`<span>${m[1]}</span> ${u(m[3])} <span>${esc(m[4].trim())}</span>`:`<span>${m[1]}</span> ${u(m[3])}`; }\n"
 "   let m=String(t).match(/^([\\s\\S]+?) asks to post in ([\\s\\S]+)$/); if(m) return `${u(m[1])} <span>asks to post in</span> ${u(m[2])}`;\n"
 "   m=String(t).match(/^Add ([\\s\\S]+?) to the group ([\\s\\S]+)$/); if(m) return `<span>Add</span> ${u(m[1])} <span>to the group</span> ${u(m[2])}`;\n"
 "   return `<span>${esc(t)}</span>`; };\n const srcs=l=>")
sub(P, '`<b style="font-weight:600">${esc(m.subject)}</b><br><span>${esc(m.from)}, ${esc(m.source)}${m.standin?\' (stand-in)\':\'\'} ${mono(when(m.at))}</span> <span class="pill">${esc(m.why)}</span>`+\n    `<p style="white-space:pre-wrap;overflow-wrap:anywhere">${esc(m.body)}</p>`',
 '`<b style="font-weight:600;overflow-wrap:anywhere">${m.source===\'decide\'?title(m.subject):u(m.subject)}</b><br><span style="overflow-wrap:anywhere">${m.from===\'AURORA\'?\'AURORA\':u(m.from)}, ${m.standin?u(m.source)+\' <span>(stand-in)</span>\':esc(m.source===\'buzz\'?\'Buzz\':m.source===\'decide\'?\'Decide\':m.source)} ${mono(when(m.at))}</span> <span class="pill">${esc(m.why)}</span>`+\n    `<p style="white-space:pre-wrap;overflow-wrap:anywhere">${m.source===\'decide\'&&/^(Stopped by budget|Budget set to)/.test(m.body)?esc(m.body):u(m.body)}</p>`')
sub(P, 'data-pl-who="${esc(p.key)}"${c.picked[p.key]?\' checked\':\'\'}> ${esc(p.name)}</label>', 'data-pl-who="${esc(p.key)}"${c.picked[p.key]?\' checked\':\'\'}> ${u(p.name)}</label>')
sub(P, '`<b style="font-weight:600">${esc(e.title)}</b>', '`<b style="font-weight:600;overflow-wrap:anywhere">${u(e.title)}</b>')
sub(P, "${esc(e.source)}${e.standin?' (stand-in)':''}</span> ${esc(e.who||(e.people||[]).map(k=>names[k]||'You').join(', '))}",
 "${esc(e.source)}</span> ${e.standin?'<span>(stand-in)</span>':''} ${e.who?u(e.who):(e.people||[]).map(k=>names[k]?u(names[k]):'<span>You</span>').join(', ')}")
sub(P, "v.projects.map(n=>btn(`data-pl-project=\"${esc(n)}\"`,mono(n)))", "v.projects.map(n=>btn(`data-pl-project=\"${esc(n)}\"`,`<bdi data-user>${mono(n)}</bdi>`))")
sub(P, "btn('data-pl-path=\"\"',mono(v.project))", "btn('data-pl-path=\"\"',`<bdi data-user>${mono(v.project)}</bdi>`)")
sub(P, "btn(`data-pl-path=\"${esc(parts.slice(0,i+1).join('/'))}\"`,mono(n))", "btn(`data-pl-path=\"${esc(parts.slice(0,i+1).join('/'))}\"`,`<bdi data-user>${mono(n)}</bdi>`)")
sub(P, "btn(`data-pl-path=\"${esc(parts.concat(e.name).join('/'))}\"`,mono(e.name))", "btn(`data-pl-path=\"${esc(parts.concat(e.name).join('/'))}\"`,`<bdi data-user>${mono(e.name)}</bdi>`)")
sub(P, '`<pre data-pl-text style="', '`<pre data-pl-text data-user style="')
sub(P, ' document.addEventListener(\'click\',async e=>{ const b=', r""" /* Projects, the Activity views (Live, Scheduled, Improved), and Search held only the mockup's sample rows.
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
  p.textContent='Search across messages, files, and jobs is not connected yet. Nothing is searched.'; s.querySelector('.en-sbox').appendChild(p); },700);
 document.addEventListener('click',async e=>{ const b=""")

T = "tree/aurora_slice/team.js"
sub(T, " const mono=v=>", " const u=t=>'<bdi data-user>'+esc(t)+'</bdi>';   // words a person or an agent wrote: never translated\n const list=(a,none)=>a.length?a.map(u).join(', '):none;\n const mono=v=>")
sub(T, "row('<b>'+esc(p.name)+'</b>'+(p.id===T.me?' (you)':''),esc(p.groups.join(', ')||'In no group yet'))", "row('<b>'+u(p.name)+'</b>'+(p.id===T.me?' <span>(you)</span>':''),list(p.groups,'In no group yet'))")
sub(T, "row('<b>'+esc(a.name)+'</b>',esc(a.groups.join(', ')||'In no group you can see'))", "row('<b>'+u(a.name)+'</b>',list(a.groups,'In no group you can see'))")
sub(T, "btn('group',esc(x.name),x.slug", "btn('group',u(x.name),x.slug")
sub(T, '<b>${esc(m.name)}</b> <span class="pill">', '<b>${u(m.name)}</b> <span class="pill">')
sub(T, '<p style="white-space:pre-wrap;overflow-wrap:anywhere">${esc(m.text)}</p>', '<p data-user dir="auto" style="white-space:pre-wrap;overflow-wrap:anywhere">${esc(m.text)}</p>')
sub(T, '<span class="lbl">Key ${mono(m.pubkey.slice(0,16))}</span>', '<span class="lbl">Key <bdi data-user>${mono(m.pubkey.slice(0,16))}</bdi></span>')
sub(T, "`<h3>${esc(g.name)}</h3>", "`<h3>${u(g.name)}</h3>")
sub(T, "row(esc(m.name),m.kind", "row(u(m.name),m.kind")
sub(T, "btn('member','Add '+esc(a.name),a.id,1)", "btn('member','Add '+u(a.name),a.id,1)")
sub(T, '${esc(p.id)}"${S.pick[p.id]?\' checked\':\'\'}> ${esc(p.name)}</label>', '${esc(p.id)}"${S.pick[p.id]?\' checked\':\'\'}> ${u(p.name)}</label>')
sub(T, '<b>${mono(r.room)}</b>', '<b><bdi data-user>${mono(r.room)}</bdi></b>')
sub(T, "r.here.length?esc(r.here.map(x=>x.name).join(', ')):'nobody'", "list(r.here.map(x=>x.name),'<span>nobody</span>')")
sub(T, "row(esc(j.name)+' joined',mono(when(j.at))+', Ledger entry '+mono(j.seq))", "row(u(j.name)+' <span>joined</span>',mono(when(j.at))+' <span>Ledger entry</span> '+mono(j.seq))")

A = "tree/aurora_slice/arabic.js"
sub(A, "const SKIP='[data-user],script,style,textarea,[contenteditable=\"true\"],[data-langswitch]';",
 "const SKIP='[data-user],script,style,textarea,[contenteditable=\"true\"],[data-langswitch]', NOATTR='[data-user],script,style,[data-langswitch]';   // a text box's own words are its writer's; its label is AURORA's")
sub(A, "function attrs(e){ if(e.closest(SKIP)) return;", "function attrs(e){ if(e.closest(NOATTR)) return;")
