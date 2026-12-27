/* Probe: every state of the Settings and Admin center windows, in Arabic, at 360 and 1280 px, on the live stack.
   argv: slice-ip mode(setup|walk). env CODE, PW, SHOTS.  Table of states at STATES; scan() is the rule. */
const {chromium}=require('playwright'), net=require('net'), states=require('./states');
/* proper names that stay in Latin letters: products, vendors, models, the mockup's sample people and desktops, and the words the walk types */
const NAMES=['AURORA','AgentVerse','Keycloak','LiveKit','ElevenLabs','Tauri','Tailscale','MagicDNS','Teams','Zoom','Webex','Microsoft','Google','Outlook','Grafana','Nextcloud','VS Code','Entra ID','Active Directory','NOCA','Freefall','Skyfall','Buzz','Mac','Enter','Español','Acme Robotics','Plant','Finance','Riyadh','Mei Tan','Omar Haddad','gpt-oss-120b','qwen3-235b','llama-3.3-70b','nemotron-super','qwen3-8b','llama-3.2-3b','captions','zzzz','quiet','retention'];
const [ip,mode]=process.argv.slice(2), {CODE,PW,SHOTS}=process.env, PORT=19300+(process.pid%600), BASE='http://127.0.0.1:'+PORT;
const fwd=net.createServer(c=>{ const u=net.connect(8765,ip); c.pipe(u).pipe(c); c.on('error',()=>u.destroy()); u.on('error',()=>c.destroy()); });
let fails=0; const ok=(n,c,x='')=>{ if(!c) fails++; console.log((c?'PASS':'FAIL')+'  '+n+(x!==''?'  ('+String(x).slice(0,600)+')':'')); };
const errs=[], outside=[]; const total={latin:new Set(), over:new Set()};
const VIEWS={'360':{width:360,height:740},'1280':{width:1280,height:800}};
const DATA=new Set();   // strings the service says are data: names, user names, desktop keys, model names
async function setup(b){ const p=await (await b.newContext()).newPage(); await p.goto(BASE+'/setup');
 const who=(u,n,role,d)=>({username:u,name:n,email:u+'@acme.test',password:PW,role,desktops:d});
 const [s,j]=await p.evaluate(async body=>{ const r=await fetch('/setup',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}); return [r.status,await r.json()]; },
  {code:CODE,workspace:'Acme Robotics',desktops:['Plant','Finance'],model:'stand-in',owner:{name:'Omar Haddad',email:'omar@acme.test',username:'omar',password:PW},
   people:[who('lena','Lena Fischer','Member',['Plant']),who('moe','Moe Schulz','Member',['Plant']),who('ada','Ada Byrne','Admin',['Plant']),who('vic','Vic Stone','Viewer',['Plant'])]});
 ok('workspace set up', s===200, s+' '+JSON.stringify(j)); }
/* The rule. Words: every text node, option, and attribute of the whole window (frame included). A mark data-user
   is trusted only when its text is a string the service sent. Layout: inside the window, inside its own box, no two
   boxes of words or controls on each other. */
const scan=(p,id)=>p.evaluate(([id,data,names])=>{
 const win=document.querySelector('.win[data-id="'+id+'"]'); if(!win) return {seen:0,latin:['no window'],over:[],marks:[]};
 document.querySelectorAll('#toasts .toast').forEach(t=>t.remove());   /* passing notices a person dismisses; not the window */
 const known=data.slice().sort((a,b)=>b.length-a.length), cut=(t,l)=>l.reduce((s,d)=>s.split(d).join(''),t), plain=t=>cut(t,names), strip=t=>plain(cut(t,known));   /* service data may sit in an option or attribute; in a text node it needs its data-user mark */
 const vis=e=>e.checkVisibility({visibilityProperty:true})&&e.getClientRects().length>0, L=/[A-Za-z]/, latin=[], over=[], marks=[]; let seen=0;
 const tag=e=>e.tagName.toLowerCase()+(typeof e.className==='string'&&e.className?'.'+e.className.split(' ')[0]:'')+' "'+(e.textContent||e.value||'').trim().slice(0,20)+'"';
 for(const e of win.querySelectorAll('[data-user]')) if(!known.includes(e.textContent.trim())&&!names.includes(e.textContent.trim())) marks.push(e.textContent.trim());
 for(const e of [win,...win.querySelectorAll('*')]){
  if(e.closest('script,style,svg')) continue;
  const opt=e.tagName==='OPTION'; if(!(opt?vis(e.closest('select')):vis(e))) continue;
  if(!e.closest('[data-user]')){
   for(const n of e.childNodes) if(n.nodeType===3&&n.nodeValue.trim()){ seen++; const t=n.nodeValue.trim(); if(L.test(opt?strip(t):plain(t))) latin.push(t); }
   for(const a of ['placeholder','aria-label','title','data-tip']) if(e.hasAttribute(a)&&L.test(strip(e.getAttribute(a)))) latin.push('@'+a+' '+e.getAttribute(a)); }
 }
 const W=win.getBoundingClientRect(); if(W.left<-1||W.right>innerWidth+1) over.push('window off screen '+Math.round(W.left)+'..'+Math.round(W.right));
 if(document.documentElement.scrollWidth>innerWidth+1) over.push('page scrolls sideways');
 const scrollBox=e=>{ for(let a=e.parentElement;a&&a!==win;a=a.parentElement){ const s=getComputedStyle(a); if(/auto|scroll|hidden/.test(s.overflowY+s.overflowX)) return a; } return win; };
 const leaves=[], stuck=e=>{ for(let a=e;a&&a!==win;a=a.parentElement) if(getComputedStyle(a).position==='sticky') return a; return null; };
 for(const e of win.querySelectorAll('*')){ if(e.closest('svg,script,style')&&e.tagName!=='svg') continue; if(e.tagName==='OPTION'||!vis(e)) continue;
  const words=[...e.childNodes].some(n=>n.nodeType===3&&n.nodeValue.trim()), ctl=/^(BUTTON|SELECT|INPUT)$/.test(e.tagName); if(!words&&!ctl) continue;
  const r=e.getBoundingClientRect(); if(r.width<2||r.height<2) continue;
  if(r.left<W.left-1||r.right>W.right+1) over.push('past the window edge '+tag(e));
  const sb=scrollBox(e); if(sb!==win){ const s=sb.getBoundingClientRect(); if(r.left<s.left-1||r.right>s.right+1) over.push('cut at the side '+tag(e)); }
  if(words&&r.width<36&&r.height>52&&e.textContent.trim().length>5) over.push('words crushed into a narrow column '+tag(e));
  if(words&&e.clientWidth>0&&e.scrollWidth>e.clientWidth+1) over.push('words wider than box '+tag(e));
  if(e.tagName==='SELECT'){ const c=document.createElement('canvas').getContext('2d'); c.font=getComputedStyle(e).font; const t=e.selectedOptions[0]?.textContent||''; if(c.measureText(t).width>e.clientWidth-18) over.push('choice does not fit its box "'+t+'" '+Math.round(c.measureText(t).width)+'>'+(e.clientWidth-18)); }
  if(words&&!ctl){ const g=document.createRange(); g.selectNodeContents(e); for(const q of g.getClientRects()) if(q.left<W.left-1||q.right>W.right+1){ over.push('line past the window '+tag(e)); break; } }
  if(!(e.closest('button')&&e.tagName!=='BUTTON')) leaves.push([e,r,sb]); }
 for(let i=0;i<leaves.length;i++) for(let j=i+1;j<leaves.length;j++){ const [a,r,s]=leaves[i],[b,q,t]=leaves[j]; if(s!==t||a.contains(b)||b.contains(a)||stuck(a)!==stuck(b)) continue;
  if(getComputedStyle(a).display==='inline'&&getComputedStyle(b).display==='inline') continue;
  const x=Math.min(r.right,q.right)-Math.max(r.left,q.left), y=Math.min(r.bottom,q.bottom)-Math.max(r.top,q.top); if(x>2&&y>2) over.push('overlap '+tag(a)+' on '+tag(b)); }
 /* every control can be brought out from under whatever floats over the window (the chat bar) */
 const at=[...win.querySelectorAll('*')].filter(e=>e.scrollTop>0||e.scrollHeight>e.clientHeight+1).map(e=>[e,e.scrollTop]);
 for(const e of win.querySelectorAll('.wc button,.wc select,.wc input')){ if(!vis(e)) continue; e.scrollIntoView({block:'center',inline:'nearest'}); const r=e.getBoundingClientRect(); if(r.width<2) continue;
  const h=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2); if(!h||!(h===e||e.contains(h)||h.contains(e))) over.push('covered '+tag(e)+' by '+(h&&(h.closest('[id]')||h).id)); }
 for(const [e,t] of at) e.scrollTop=t;
 return {seen,latin:[...new Set(latin)],over:[...new Set(over)],marks:[...new Set(marks)]}; },[id,[...DATA],NAMES]);
async function learn(p){ const [a,s]=await p.evaluate(async()=>Promise.all(['/admin','/settings'].map(async u=>{ const r=await fetch(u); return r.ok?r.json():null; })));
 const cap=k=>k.replace(/_/g,' ').replace(/^./,c=>c.toUpperCase());
 if(a) for(const u of a.users){ DATA.add(u.name); DATA.add(u.username); u.desktops.forEach(d=>{ DATA.add(cap(d)); DATA.add(d); }); }
 if(a) a.desktops.forEach(d=>{ DATA.add(cap(d.key)); DATA.add(d.key); });
 if(s) for(const r of s.rows) if(r.key==='sys.model') r.options.filter(Boolean).forEach(m=>DATA.add(m)); }
async function check(p,view,state,id){ await p.waitForTimeout(500); const r=await scan(p,id), n=view+' '+state;
 r.latin.forEach(x=>total.latin.add(x)); r.over.forEach(x=>total.over.add(view+' '+x));
 ok(n+': words on screen, right to left', r.seen>0&&await p.evaluate(id=>getComputedStyle(document.querySelector('.win[data-id="'+id+'"] .wc')).direction==='rtl',id), r.seen+' text runs');
 ok(n+': 0 Latin-letter UI strings', !r.latin.length, r.latin.join(' | '));
 ok(n+': no overflow or overlap', !r.over.length, r.over.join(' | '));
 ok(n+': only service data is marked as data', !r.marks.length, r.marks.join(' | '));
 if(SHOTS) await p.screenshot({path:SHOTS+'/'+n.replace(/\W+/g,'_')+'.png'}); }
async function person(b,view,user){ const c=await b.newContext({viewport:VIEWS[view]}); await c.addInitScript(()=>localStorage.setItem('aurora.lang','ar'));
 const p=await c.newPage(); p.setDefaultTimeout(60000);
 p.on('pageerror',e=>errs.push(String(e).slice(0,160))); p.on('console',m=>{ if(m.type()==='error'&&!/status of (401|403|409|503)/.test(m.text())) errs.push(m.text().slice(0,160)); });
 p.on('request',r=>{ const u=r.url(); if(!u.startsWith('data:')&&!u.startsWith('blob:')&&new URL(u).host!=='127.0.0.1:'+PORT) outside.push(u); });
 await p.goto(BASE+'/'); await p.fill('[name=username]',user); await p.fill('[name=password]',PW);
 await Promise.all([p.waitForNavigation({waitUntil:'load'}),p.click('button[type=submit]')]); await p.waitForSelector('#wkB',{state:'attached'}); await p.waitForTimeout(1500);
 if(await p.locator('#gate').isVisible()){ await p.locator('#gate .btn').first().click(); await p.waitForTimeout(2200); }
 return p; }
const show=async(p,id)=>{ await p.evaluate(()=>document.querySelectorAll('.win [data-act="close"],.win [aria-label="Close"],.win [aria-label="إغلاق"]').forEach(x=>x.click())); await p.waitForTimeout(400); await p.evaluate(id=>AURORA_OPEN(id),id); await p.waitForTimeout(1200); };
const settle=p=>p.evaluate(()=>document.activeElement&&document.activeElement.blur());
const api=(p,path,body)=>p.evaluate(async([u,b])=>{ const r=await fetch(u,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}); return [r.status,await r.json()]; },[path,body]);
const pick=async(p,key,v)=>{ const r=p.waitForResponse(x=>x.url().endsWith('/settings')&&x.request().method()==='POST'); const s=p.locator(`[data-aset-key="${key}"]`);
 if(await s.evaluate(e=>e.tagName)==='SELECT') await s.selectOption(v); else { await s.fill(v); await s.dispatchEvent('change'); } await r; await p.waitForTimeout(700); };
const inject=async(p,url,body)=>{ await p.route('**'+url,r=>r.fulfill({status:503,contentType:'application/json',body:JSON.stringify({error:body})})); };
async function walk(b,view){
 const p=await person(b,view,'omar'); await learn(p);
 await show(p,'settings'); await p.waitForSelector('[data-aset-row]'); await p.waitForSelector('[data-adm-open]');
 await states(p,state=>check(p,view,state,'settings'));
 await pick(p,'sys.airgap','true'); await check(p,view,'settings saved','settings');
 await pick(p,'sys.airgap','false');
 await pick(p,'aur.worker_answer','approvable'); await pick(p,'aur.worker_answer','in-scope');
 await pick(p,'sys.model','stand-in-large'); await check(p,view,'settings model chosen','settings'); await pick(p,'sys.model','stand-in');
 await pick(p,'aur.warn','200'); await check(p,view,'settings refused: out of range','settings');
 await p.locator('[data-adm-open]').evaluate(e=>e.click()); await p.waitForSelector('[data-adm-user]'); await check(p,view,'admin','admincenter');
 /* display law: a person whose name is a phrase of the closed list keeps it (the name is changed on the way to the browser) */
 DATA.add('Set budget'); await p.route('**/admin',async r=>{ const got=await r.fetch(), v=await got.json(); v.users.find(u=>u.username==='vic').name='Set budget'; await r.fulfill({response:got,json:v}).catch(()=>{}); });
 await show(p,'admincenter'); await p.waitForFunction(()=>/set budget|ميزانية/i.test(document.querySelector('[data-adm-user="vic"] b')?.textContent||''),null,{timeout:60000}).catch(()=>{}); const shown=await p.$eval('[data-adm-user="vic"] b',e=>e.textContent); ok(view+' a person named like a phrase of the list (Set budget) is not translated', shown==='Set budget', shown);
 await p.unrouteAll({behavior:'ignoreErrors'}); DATA.delete('Set budget'); await show(p,'admincenter'); await p.waitForSelector('[data-adm-user]');
 const desk='[data-adm-desk="plant"]';
 await p.click(desk+' [data-adm-do="budget"]'); await p.waitForTimeout(900); await check(p,view,'admin no number typed','admincenter');
 await p.fill(desk+' input','500'); await p.click(desk+' [data-adm-do="budget"]'); await p.waitForSelector(desk+' [data-adm-do="bno"]'); await settle(p); await check(p,view,'admin budget held','admincenter');
 await p.click(desk+' [data-adm-do="bno"] >> nth=-1'); await p.waitForTimeout(1200);
 /* a real role change made with the Arabic window: the word changes, the value sent must not */
 const sel='[data-adm-user="moe"] select', to=await p.$eval(sel,e=>e.options[0].value); await p.selectOption(sel,{index:0}); await settle(p);
 const sent=p.waitForResponse(x=>x.url().endsWith('/admin/role')); await p.click('[data-adm-user="moe"] [data-adm-do="role"]'); const got=await sent;
 ok(view+' role change asked from the Arabic window is accepted', got.status()===200, got.status()+' sent '+got.request().postData()+' '+await got.text());
 await p.waitForTimeout(900); await check(p,view,'admin role held','admincenter');
 if(got.status()===200){ const yes=p.waitForResponse(x=>x.url().endsWith('/admin/decide')); await p.click('[data-adm-waiting] [data-adm-do="yes"]'); ok(view+' role change approved', (await yes).status()===200);
  await p.waitForTimeout(1500); await check(p,view,'admin role changed','admincenter'); }
 /* refusals and outages the window can be told about; the two 503 bodies are injected in the browser */
 const rq=p.waitForResponse(x=>x.url().endsWith('/admin/decide')); await p.evaluate(()=>{ const b=document.createElement('button'); b.dataset.admDo='yes'; b.dataset.id='gone'; document.body.appendChild(b); b.click(); b.remove(); }); await rq; await p.waitForTimeout(900); await check(p,view,'admin refused: nothing to decide','admincenter');
 await inject(p,'/admin','Keycloak answered 500 to GET /users?max=200'); await show(p,'admincenter'); await check(p,view,'admin 503 identity (injected)','admincenter');
 await p.unroute('**/admin'); await inject(p,'/admin','<urlopen error [Errno -3] Temporary failure in name resolution>'); await show(p,'admincenter'); await check(p,view,'admin 503 network (injected)','admincenter');
 await p.unroute('**/admin'); await inject(p,'/settings','<urlopen error timed out>'); await show(p,'settings'); await check(p,view,'settings 503 (injected)','settings');
 await p.context().close();
 /* people who may not change things */
 for(const who of ['lena','vic']){ const m=await person(b,view,who); await show(m,'settings'); await m.waitForSelector('[data-aset-row]'); await check(m,view,'settings as '+who,'settings');
  await show(m,'admincenter'); await check(m,view,'admin refused as '+who,'admincenter'); await m.context().close(); }
}
(async()=>{ await new Promise(r=>fwd.listen(PORT,'127.0.0.1',r));
 const b=await chromium.launch({args:['--no-proxy-server']});
 if(mode==='setup') await setup(b); else for(const v of (process.env.V||'360,1280').split(',')){ try{ await walk(b,v); }catch(e){ ok(v+' walk ran to the end',false,String(e).split('\n')[0]+' '+(String(e).split('\n').filter(l=>/intercepts|not stable|not visible|detached|outside/.test(l))[0]||'')+' at '+(String(e.stack).match(/walk\.js:\d+/)||[''])[0]); } }
 if(mode!=='setup'){ ok('no page errors, no outside request', !errs.length&&!outside.length, errs.concat(outside).slice(0,4).join(' | '));
  console.log('## distinct Latin-letter UI strings '+total.latin.size+', distinct layout faults '+total.over.size);
  if(total.latin.size) console.log('## latin: '+[...total.latin].join(' | ').slice(0,1500)); }
 await b.close(); fwd.close(); console.log(fails+' failed'); process.exit(fails?1:0);
})().catch(e=>{ console.log('FAIL  stopped: '+e); process.exit(1); });
