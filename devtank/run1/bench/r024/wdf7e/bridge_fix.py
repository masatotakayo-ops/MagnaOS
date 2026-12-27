# The card law: a server job's status on screen is copied from /state, never computed by the page.
def sub(path, old, new):
    s = open(path).read(); assert s.count(old) == 1, (path, old, s.count(old)); open(path, "w").write(s.replace(old, new))
B = "master/aurora_slice/bridge.js"
# 1. a server card is out of reach of both mockup demo timers (sim && g<4 is false; !sim is false)
sub(B, "Object.assign(o,{id:job,t:TEXTS[job]||text,own:'Olga',s:'running',upd:'now',due:'Today',b:[0,1],dec:null,det:WORK[0].det,now:'Running in the slice (mock worker).'});",
       "Object.assign(o,{id:job,t:TEXTS[job]||text,own:e.actor,s:'running',upd:'now',due:'Today',b:[0,1],dec:null,det:undefined,sim:1,g:6,now:'Running in the slice (mock worker).'});")
sub(B, "if(job in ANS) Object.assign(o,{own:e.actor,det:undefined,now:ANS[job]||'Asking the model.'});",
       "if(job in ANS) o.now=ANS[job]||'Asking the model.';")
# 2. status from the server after every pull
sub(B, " /* one pull at a time,", """ /* The card law: status comes from /state. Events animate, they do not decide. */
 const SHOW={running:'running',held:'held',verifying:'running',replan:'waiting',done:'done',failed:'paused',cancelled:'paused'};
 function settle(s){ let ch=0; for(const [id,state] of Object.entries(s.jobs||{})){ const o=card(id); if(!o||!o.sim) continue;
   const asks=Object.values(s.decide||{}).some(d=>d.job===id), want=state==='queued'?(asks?'waiting':'scheduled'):SHOW[state];
   const g=want==='done'?8:6; if(o.s!==want||o.g!==g){ o.s=want; o.g=g; ch=1; } }
   if(ch&&st.wins.work) upd('work'); }
 /* one pull at a time,""")
sub(B, "const s=await (await fetch('/state?after='+seen)).json(); text=s.text;",
       "const res=await fetch('/state?after='+seen); if(!res.ok) return; const s=await res.json(); text=s.text;")
sub(B, "for(const e of s.events){ if(e.seq<=seen) continue; seen=e.seq; apply(e); } })",
       "for(const e of s.events){ if(e.seq<=seen) continue; seen=e.seq; apply(e); } settle(s); })")
# 3. a reload, or another person's action, shows without typing anything
sub(B, " window.SLICE={", " if(!NAIVE){ pull(); setInterval(()=>{ if(!document.hidden) pull(); },4000); }\n window.SLICE={")
S = "master/aurora_slice/server.py"
sub(S, "                return self._send(200, *got)\n                return self._send(200, *got)\n", "                return self._send(200, *got)\n")
sub(S, '"open": list(app.board.decide),\n', '"open": list(app.board.decide),\n                    "jobs": {j.id: j.state for j in app.jobs.values()}, "decide": app.board.decide,\n')
