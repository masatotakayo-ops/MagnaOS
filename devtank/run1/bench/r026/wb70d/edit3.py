def edit(path, pairs):
    s=open(path).read()
    for a,b in pairs:
        assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
    open(path,'w').write(s)
edit('master/aurora_slice/bridge.js',[
 ("""'Your request may not have reached the service. Look in Work when it answers again.',{quiet:true});
 const post=(path,body)=>fetch(""","""'Your request may not have reached the service. Look in Work when it answers again.',{quiet:true});
 const notSent=()=>toast('AURORA is unavailable','Nothing was sent. Try again when it answers.',{quiet:true});
 const post=(path,body)=>DOWN?Promise.resolve(notSent()):fetch("""),
])
edit('master/deploy/outage_browser.js',[
 ("'no read timeout':{rule:'no notice',red:['pause'],swap:t=>t.replace('{signal:AbortSignal.timeout(READ_MS)}','{}')}};",
  "'no read timeout':{rule:'no notice',red:['kill','pause'],swap:t=>t.replace('{signal:AbortSignal.timeout(READ_MS)}','{}')},\n  'sends into a silent service':{rule:'silent ask',red:['pause'],ask:true,swap:t=>t.replace('const post=(path,body)=>DOWN?Promise.resolve(notSent()):','const post=(path,body)=>')}};"),
 ("for(const [n,p] of Object.entries(plants)){ const x=await look(p,marks), r=broken(x)","for(const [n,p] of Object.entries(plants)){ if(p.spec.ask) continue; const x=await look(p,marks), r=broken(x)"),
 ("""  if(mode!=='503'){ await clean.work.keyboard.press('Control+k'); await clean.work.fill('#cmdIn','is anyone there '+mode); await clean.work.press('#cmdIn','Enter');
   ok(mode+': a question typed now is answered with a notice, not silence', await until(async()=>(await clean.work.locator('.toast').allInnerTexts()).join(' ').includes('AURORA is unavailable'),20)); }""",
  """  if(mode!=='503'){
   ok(mode+': a question typed now is answered with a notice, not silence', await told(clean.work,mode));
   const x=plants['sends into a silent service'], red=mode==='pause';
   ok(mode+' plant "sends into a silent service" '+(red?'goes red on silent ask':'stays green (control)'), await told(x,mode+' planted')!==red); }"""),
 ("(async()=>{\n const b=","""// types a question in the command bar; true when a notice about the outage appears
const told=async(p,tag)=>{ await p.evaluate(()=>document.querySelectorAll('.toast').forEach(t=>t.remove())); await p.keyboard.press('Control+k'); await p.fill('#cmdIn','is anyone there '+tag); await p.press('#cmdIn','Enter');
 return until(async()=>(await p.locator('.toast').allInnerTexts()).join(' ').includes('AURORA is unavailable'),15); };

(async()=>{
 const b="""),
 (" ok('no page errors on the clean tabs'"," ok('no question typed while unavailable became a job on the clean tab', !(await board(seed)).jobs.some(j=>/is anyone there (kill|pause)$/.test(j.text)));\n ok('no page errors on the clean tabs'"),
])
