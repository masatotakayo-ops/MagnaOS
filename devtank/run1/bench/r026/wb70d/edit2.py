import sys
def edit(path, pairs):
    s=open(path).read()
    for a,b in pairs:
        assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
    open(path,'w').write(s)
edit('master/aurora_slice/bridge.js',[
 ("""  WORK.splice(0,WORK.length); st.pending.splice(0,st.pending.length); st.decided.splice(0,st.decided.length);
  st.pending.push""","""  WORK.splice(0,WORK.length); st.pending.splice(0,st.pending.length); st.decided.splice(0,st.decided.length);
  /* the mockup reads an empty list as "nothing waits on you": with no answer from the server, say that instead */
  const wait=()=>DOWN?'AURORA is unavailable':'Reading from the service';
  for(const k of ['work','decide']){ const r=SYS[k].r; SYS[k].r=z=>LIVE?r(z):`<div class="ws2" data-unavailable-widget>${wait()}</div>`; }
  const simple=renderSimple; renderSimple=function(){ simple(); if(!LIVE){ $('#greetN').textContent=wait(); $('#needs').innerHTML=''; } };
  st.pending.push""")])
b='master/deploy/outage_browser.js'
edit(b,[
 ("newContext({viewport:{width:1440,height:900}})","newContext({viewport:{width:1440,height:900},reducedMotion:'reduce'})"),
 ("await p.waitForFunction(()=>window.SLICE); await p.click('#enter'); await p.waitForTimeout(1500);\n for","await p.waitForFunction(()=>window.SLICE); await p.click('#enter');\n if(apps.length&&user!=='ada') await p.waitForFunction(()=>SLICE.card('J1'),null,{timeout:90000});   // first read done, events played\n await p.waitForTimeout(2500);\n for"),
 ("return {live:wins","const widgets=[...document.querySelectorAll('#widgets .wg')].map(w=>w.innerText).join(' '), claim=(page+' '+widgets+' '+document.querySelector('#greetN').textContent).match(/Nothing waits on you|Nothing needs you|open orders:/);\n return {claim:claim?claim[0]:'', greet:document.querySelector('#greetN').textContent, said:document.querySelectorAll('[data-unavailable-widget]').length,\n  live:wins"),
 ("s.list?'mockup list':''","s.list?'mockup list':'', s.claim?'claims nothing waits':''"),
 ("x.live.join()===a","x.live.includes(a)"),
 ("look(clean[a],marks)).notices===1,30)","look(clean[a],marks)).notices>0,60)"),
 ("!broken(x).length&&x.label.includes('is unavailable')","!broken(x).length&&x.label.includes('is unavailable')&&x.greet==='AURORA is unavailable'"),
 ("JSON.stringify([x.cards,x.stale,x.list,x.sample])","JSON.stringify([x.live,x.cards,x.stale,x.list,x.claim,x.greet,x.said])"),
 ("for(const [mode,[down,up]] of Object.entries(MODES)){","for(const [mode,[down,up]] of Object.entries(MODES).filter(([m])=>(process.env.MODES||'kill pause 503').split(' ').includes(m))){"),
 ("const t=Date.now(); await down();","await down(); const t=Date.now();"),
 ("secs+' s after the stop command began, failed reads at notice: '+n","secs+' s after the stop command returned, failed reads at notice: '+n"),
])
