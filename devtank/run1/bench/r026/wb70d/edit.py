import sys
p=sys.argv[1]; s=open(p).read()
def sub(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
sub(" const WARN={}; let seen=-1, busy=Promise.resolve(), LIVE=null, DOWN='';",
""" const WARN={}; let seen=-1, busy=Promise.resolve(), LIVE=null, DOWN='', READING=0;
 const READ_MS=8000;   // a read with no answer in this time counts as a lost service""")
sub(""" const post=(path,body)=>fetch(""",""" const lostAsk=()=>toast('AURORA is unavailable','Your request may not have reached the service. Look in Work when it answers again.',{quiet:true});
 const post=(path,body)=>fetch(""")
sub("""   if(r.ok&&out.job) toast('AURORA answered '+out.job,out.said,{quiet:true}); });""",
"""   if(r.ok&&out.job) toast('AURORA answered '+out.job,out.said,{quiet:true}); }).catch(lostAsk);""")
sub(""" const head=()=>LIVE?(DOWN?`<p class="lbl" role="status">The service cannot be reached. Showing the last answer.</p>`:''):`<p class="lbl" role="status">${DOWN?'The service cannot be reached.':'Reading from the service.'}</p>`;""",
""" /* No answer from the server, no data on screen: a labelled notice stands where the screen was. */
 const away=(app,name)=>`<div data-live="${app}"${DOWN?' data-unavailable':''} style="padding:16px"><p class="lbl" role="status">${DOWN?name+' is unavailable. The service did not answer. Nothing is shown until it answers again.':'Reading from the service.'}</p></div>`;""")
sub(""" function workBody(){ const L=jobs()""",""" function workBody(){ if(!LIVE) return away('work','Work');
  const L=jobs()""")
sub("""<div class="kb">${head()}<div""","""<div class="kb"><div""")
sub(""" function decideBody(){ const D=LIVE?LIVE.decide:[];""",""" function decideBody(){ if(!LIVE) return away('decide','Decide');
  const D=LIVE?LIVE.decide:[];""")
sub("""height:100%;box-sizing:border-box">${head()}<div class="nh">""","""height:100%;box-sizing:border-box"><div class="nh">""")
sub("""  if(!B) return `<div data-live="ledger">${head()}</div>`;""","""  if(!B) return away('ledger','Ledger');""")
sub("""<div data-live="ledger" style="padding:4px 2px">${head()}<h2""","""<div data-live="ledger" style="padding:4px 2px"><h2""")
sub("""const get=async path=>{ const r=await fetch(at(path));""","""const get=async path=>{ const r=await fetch(at(path),{signal:AbortSignal.timeout(READ_MS)});""")
sub(""" function pull(){ return busy=busy.then(async()=>{""",""" /* A failed or unanswered read empties every list the server filled, the mockup's own included. */
 function lost(e){ DOWN=String(e); if(NAIVE) return; LIVE=null;
  for(const d of st.pending) delete DX[d.id];
  WORK.splice(0,WORK.length); st.pending.splice(0,st.pending.length); st.decided.splice(0,st.decided.length);
  draw(); }
 function pull(){ READING++; return busy=busy.then(async()=>{""")
sub("""  }).catch(e=>{ DOWN=String(e); if(!NAIVE) draw(); }); }""","""  }).catch(lost).finally(()=>{ READING--; }); }""")
sub("""renderDock(); draw(); setInterval(pull,2000); pull();""","""renderDock(); draw(); setInterval(()=>{ if(!READING) pull(); },2000); pull();""")
open(p,'w').write(s)
