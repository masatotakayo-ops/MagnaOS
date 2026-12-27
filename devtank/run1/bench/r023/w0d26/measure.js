// node measure.js BASEURL TOKEN MODE OUT  : opens every screen of the SERVED interface and records what backs it.
// Taint: every backend string under text/title/body gets the marker; a screen that shows it renders backend data.
const {chromium}=require('playwright'),fs=require('fs');
const [,, BASE, TOKEN, MODE, OUT]=process.argv, M='QZX7';
const REQ="Chase the delayed shipment in line3_shipment.json with SolderCo and tell Plant leads";
const taint=(v,k)=>typeof v==='string'?(/^(text|title|body|evidence)$/.test(k)?v+' '+M:v):Array.isArray(v)?v.map(x=>taint(x,k)):v&&typeof v==='object'?Object.fromEntries(Object.entries(v).map(([a,x])=>[a,taint(x,a)])):v;
(async()=>{
 const b=await chromium.launch(), ctx=await b.newContext({viewport:{width:1400,height:900},extraHTTPHeaders:{Authorization:'Bearer '+TOKEN}}), pg=await ctx.newPage();
 const out={outside:[],errors:[],calls:[],screens:{},ask:{},routes:{}};
 pg.on('pageerror',e=>out.errors.push(e.message)); pg.on('console',m=>{if(m.type()==='error')out.errors.push(m.text())});
 await pg.route('**/*',async r=>{const u=new URL(r.request().url());
  if(u.origin!==BASE){out.outside.push(u.host);return r.abort()}
  if(u.pathname!=='/') out.calls.push(r.request().method()+' '+u.pathname);
  if(u.pathname==='/'){const res=await r.fetch();let h=await res.text();
   // test hook only: the mockup's code is block-scoped
   const i=h.lastIndexOf('\n}\n\n</script>');h=h.slice(0,i)+'\nwindow.__X={APPS,open:i=>open(i),close:i=>close(i),st};'+h.slice(i);return r.fulfill({response:res,body:h})}
  if(u.pathname==='/state'){const res=await r.fetch();return r.fulfill({response:res,json:taint(await res.json(),'')})}
  r.continue()});
 const url=BASE+'/?noboot&desktop=plant'+(MODE==='naive'?'&bridge=naive':'');
 const load=async()=>{await pg.goto(url,{waitUntil:'load'});await pg.waitForTimeout(1500)};
 await load();
 out.shownOnLoad=await pg.evaluate(M=>document.body.innerText.includes(M),M); out.callsOnLoad=out.calls.slice();
 await pg.evaluate(()=>window.SLICE&&SLICE.pull()); await pg.waitForTimeout(800);   // the page itself never asks on load
 const read=sel=>pg.evaluate(([sel,M])=>{const e=typeof sel==='string'?document.querySelector(sel):null;const t=e?e.textContent:'';return {chars:t.trim().length,live:t.includes(M)}},[sel,M]);
 const top=()=>pg.evaluate(M=>{const w=[...document.querySelectorAll('#wins .win')].pop();return w?{chars:w.innerText.length,live:w.innerText.includes(M),id:w.dataset.id}:{chars:0,live:false}},M);
 const shut=()=>pg.evaluate(()=>document.querySelectorAll('#wins .win').forEach(w=>{for(const k of Object.keys(__X.st.wins))if(__X.st.wins[k]===w)delete __X.st.wins[k];w.remove()}));
 const add=(id,r)=>{const o=out.screens[id];out.screens[id]=o?{chars:Math.max(o.chars,r.chars),live:o.live||r.live}:{chars:r.chars,live:r.live}};
 // shell panels, read before any window is opened
 for(const id of await pg.evaluate(()=>[...document.body.children].filter(e=>e.id).map(e=>e.id))) add('shell:'+id,await read('#'+id));
 const apps=await pg.evaluate(()=>Object.keys(__X.APPS));
 for(const a of apps){await shut();const before=out.calls.length;
  await pg.evaluate(a=>{try{__X.open(a)}catch(e){console.error(e.message)}},a);await pg.waitForTimeout(350);const r=await top();add('app:'+a,r);out.screens['app:'+a].calls=out.calls.slice(before)}
 const sub=async(app,attr,prefix,click)=>{await shut();await pg.evaluate(a=>__X.open(a),app);await pg.waitForTimeout(600);
  const keys=await pg.evaluate(([attr,f])=>[...new Set([...document.querySelectorAll('#wins .win '+attr)].map(e=>e.getAttribute(f)))],[click(''),attr]);
  for(const k of keys){const ok=await pg.evaluate(s=>{const e=document.querySelector('#wins .win '+s);if(e)e.click();return !!e},click(k));if(!ok)continue;await pg.waitForTimeout(250);add(prefix+k,await top());if(k==='now')out.nowView=await pg.evaluate(()=>[...document.querySelectorAll('#wins .win')].pop().innerText.replace(/\n+/g,' | ').slice(0,900))}};
 await sub('aurora','data-au','view:',k=>k?`[data-au="${k}"]`:'[data-au]');
 await sub('admincenter','data-v','admin:',k=>k?`[data-ad="go"][data-v="${k}"]`:'[data-ad="go"]');
 await sub('settings','data-stsec','settings:',k=>k?`[data-stsec="${k}"]`:'[data-stsec]');
 // setup wizard: its steps are the list in the left rail
 await shut();await pg.evaluate(()=>__X.open('setup'));await pg.waitForTimeout(800);
 const steps=await pg.evaluate(()=>{const w=[...document.querySelectorAll('#wins .win')].pop();const t=w.innerText.split('\n').map(s=>s.trim());const r=[];for(let i=0;i<t.length-1;i++)if(t[i]===String(r.length+1))r.push(t[i+1]);return r});
 for(const s of steps) add('setup:'+s,await top());
 // Work with the backend's job: how many cards are the mockup's own?
 await shut();await pg.evaluate(()=>__X.open('work'));await pg.waitForTimeout(600);
 out.work=await pg.evaluate(M=>{const t=[...document.querySelectorAll('#wins .win')].pop().innerText;return {ids:[...new Set(t.match(/\b(WO-\d+|J\d+)\b/g)||[])],live:t.includes(M)}},M);
 // every place a person can type a request: which calls leave the page?
 const entries={'ask-window':['app:ask','#wins .win .chatf input'],'home-ask-bar':[null,'#askForm input'],'command-bar':[null,'#cbar input']};
 for(const [name,[app,sel]] of Object.entries(entries)){await load();
  if(app){await pg.evaluate(a=>__X.open(a),app.slice(4));await pg.waitForTimeout(700)}
  const n=out.calls.length;const found=await pg.evaluate(([sel,q])=>{const i=document.querySelector(sel);if(!i)return false;document.querySelector('#cbar').classList.add('open');i.focus();i.value=q;i.dispatchEvent(new Event('input',{bubbles:true}));
    i.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true,cancelable:true}));if(i.form&&i.form.isConnected&&i.value===q)i.form.requestSubmit();return true},[sel,REQ]);
  await pg.waitForTimeout(1500);out.ask[name]={found,calls:out.calls.slice(n)}}
 // every route a row may claim: does the running service know it? (empty body: a known POST refuses, an unknown one is 404)
 for(const p of ['GET /state','GET /desktops','GET /workspace','POST /say','POST /decide','POST /budget','POST /model/ask','POST /meeting/token','POST /meeting/hook','POST /ask','GET /ledger','GET /people','GET /settings']){
  const [m,path]=p.split(' ');const res=await ctx.request.fetch(BASE+path,m==='GET'?{}:{method:m,data:{desktop:'plant'},headers:{'Content-Type':'application/json'}});
  const t=await res.text();out.routes[p]={status:res.status(),known:!(res.status()===404&&t.includes('no such path'))}}
 out.outside=[...new Set(out.outside)];fs.writeFileSync(OUT,JSON.stringify(out,null,1));await b.close();
})();
