/* check.js [shots]: every window of this cell's list in Arabic and in English, at 1280x800 and 360x740.
   env BASE, and TOKS (test server) or PW + WHO (live stack: signs in through the served page). MODE=setup: only /setup. */
const {chromium}=require('playwright');const B=process.env.BASE,T=process.env.TOKS&&JSON.parse(process.env.TOKS),PW=process.env.PW,WHO=process.env.WHO||'ada',SHOTS=process.argv[2]||'';
const IDS='store engines mcp terminal vscode devices sovconn airgap updates backups channels compliance orgchart integrations passwords widgets wall stage'.split(' ');
const NAMES='Mei|Tan|Arun|Mehta|Kenji|Watanabe|Priya|Raman|Hana|Kim|Chen|Wei|Nora|Abdullah|Ravi|Iyer|Tomás|Herrera|Sofia|Lindqvist|Daniel|Cho|Lena|Fischer|Grace|Okafor|Marcus|Reid|Aisha|Rahman|Felix|Braun|Lucía|Torres|Omar|Haddad|Kumar|Marsh|Tom|Ana|Ruiz|Sam|Lee|Nair|Robin|Northwind|Cycles|Viadox|Retail|Harbor|Freight|Bluepeak|Kestrel|Parts|Aurum|Acme|Robotics';
const PROD='AURORA|OS|Fabline|AgentVerse|Keycloak|LiveKit|Buzz|Microsoft|Teams|Zoom|Webex|Cisco|Google|Slack|Discord|Telegram|Tailscale|Docker|Git|GitHub|Python|Ruff|VS|Code|Claude|Codex|Gemini|CLI|pi|Antigravity|Oh|My|Pi|Hermes|Agent|Pipecat|Voice|Gitea|LiteLLM|Plane|Uptime|Kuma|Vaultwarden|Immich|Paperless|ngx|Dozzle|Garage|S3|ntfy|Yield|Analyst|Supplier|Risk|Shift|Handover|SECS|GEM|Bridge|Board|Brief|Report|Writer|8D|Ledger|MCP|API|SPC|AOI|OEE|HUMAIN|Signature|Scape|KSA|Outlook|Gmail|NVIDIA|NIM|Skyfall|Freefall|Umbrel|Runtipi|Coolify|restic|ZFS|OpenAI|Anthropic|Magna|AI|Northbeam|Analytics|Systems|Plant|GB|TB|UTC|USD|kWh|Docs|Vision|Reviewer|Planner|Sentinel|GitLens|Entra|ID|Llama|nemotron|super|JSON|CSV|GPU|NAS|L40S|Qwen3|gpt|oss|Whisper|large|Exchange|Español|Ollama|UTF|Google Workspace|Workspace|Nextcloud|Grafana';
let fails=0;const ok=(n,c,x='')=>{if(!c)fails++;console.log((c?'PASS':'FAIL')+'  '+n+(x?'  ('+String(x).slice(0,600)+')':''));};
const scan=(p,sel)=>p.evaluate(([sel,names,prod])=>{const left=[],over=[];let seen=0,ar=0,kept=0;const re=new RegExp('\\b('+names+'|'+prod+')\\b','g');
 const shown=e=>e.checkVisibility({opacityProperty:true,visibilityProperty:true})&&e.getClientRects().length;
 /* left: Latin words that are not a name, a product, an id, an address, a path, or a command */
 const words=t=>{t=t.replace(/\s+/g,' ').trim();if(/[\u0600-\u06ff]/.test(t)||/[\/_@#]|\.[a-z]{2,}|^[•\s]+\w{4}$|^[a-z0-9.\- ]+$/.test(t))return false;return /[A-Za-z]{3}/.test(t.replace(re,''));};
 const roots=[...document.querySelectorAll(sel)].filter(shown);
 for(const root of roots){for(const e of [root,...root.querySelectorAll('*')]){if(e.closest('script,style,svg,[data-user],[data-langswitch]')||!shown(e))continue;
  const skip=e.closest('[translate="no"]');
  for(const n of e.childNodes)if(n.nodeType===3&&n.nodeValue.trim()){seen++;if(/[\u0600-\u06ff]/.test(n.nodeValue))ar++;if(skip)kept++;else if(words(n.nodeValue))left.push(n.nodeValue.trim());}
  if(!skip)for(const a of ['placeholder','aria-label','title','data-tip'])if(e.hasAttribute(a)&&words(e.getAttribute(a)))left.push('@'+e.getAttribute(a));
  const r=e.getBoundingClientRect();if(r.width<2||r.height<2)continue;
  let s=null;for(let a=e.parentElement;a&&a!==root.parentElement;a=a.parentElement)if(/auto|scroll|hidden|clip/.test(getComputedStyle(a).overflowX)){s=a;break;}
  const who=e.tagName.toLowerCase()+(typeof e.className==='string'&&e.className?'.'+e.className.trim().split(/\s+/)[0]:'');
  if(!s&&(r.left<-1.5||r.right>innerWidth+1.5))over.push('off screen '+who);
  else if(s){const box=s.getBoundingClientRect(),cs=getComputedStyle(e);if((r.left<box.left-1.5||r.right>box.right+1.5)&&!/auto|scroll/.test(getComputedStyle(s).overflowX)&&cs.textOverflow!=='ellipsis'&&cs.position!=='absolute')over.push('clipped '+who);}
  if([...e.childNodes].some(n=>n.nodeType===3&&n.nodeValue.trim())&&e.clientWidth>0&&e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).textOverflow!=='ellipsis')over.push('words wider than box '+who);}}
 if(document.documentElement.scrollWidth>innerWidth+1)over.push('page scrolls sideways');
 return {roots:roots.length,seen,ar,kept,left:[...new Set(left)],over:[...new Set(over)],rtl:document.documentElement.dir==='rtl'};},[sel,NAMES,PROD]);
(async()=>{const b=await chromium.launch({args:['--no-proxy-server']});const tot={};
for(const [view,w,h] of [['wide',1280,800],['phone',360,740]])for(const lang of ['ar','en']){
 const k=view+' '+lang,t=tot[k]={screens:0,left:0,overScreens:0,over:{},errs:[]};const list=[];
 const c=await b.newContext({viewport:{width:w,height:h},extraHTTPHeaders:T?{Authorization:'Bearer '+T[WHO]}:{}});const p=await c.newPage();
 p.on('pageerror',e=>t.errs.push(String(e).slice(0,200)));
 await p.addInitScript(l=>localStorage.setItem('aurora.lang',l),lang);
 const take=async(name,sel)=>{await p.waitForTimeout(300);const r=await scan(p,sel);t.screens++;t.left+=r.left.length;t.over[name]=r.over;
  if(!r.roots||!r.seen){ok(k+' '+name+' on screen',false,'no words');return;}
  if(lang==='ar'){ok(k+' '+name+': right to left, no untranslated words',r.rtl&&!r.left.length,(r.rtl?'':'ltr ')+r.left.length+': '+r.left.join(' | '));list.push(name+' '+r.left.length+'/'+r.over.length+(r.kept?' kept '+r.kept:''));}
  if(SHOTS)await p.screenshot({path:SHOTS+'/'+view+'_'+lang+'_'+name+'.png'});};
 await p.goto(B+(process.env.MODE==='setup'?'/setup':'/'));
 if(process.env.MODE==='setup'){await p.waitForFunction(()=>window.__setupReady,null,{timeout:20000});
  for(let i=0;i<14;i++){const went=await p.evaluate(i=>{const t=[...document.querySelectorAll('.wz2 [data-wz2="goto"]')];if(!t[i])return 0;t[i].click();return 1;},i);if(!went)break;await take('setup_step'+(i+1),'.win[data-id="setup"]');}
 }else{
  if(!T){await take('signin','body');await p.fill('[name=username]',WHO);await p.fill('[name=password]',PW);await Promise.all([p.waitForNavigation(),p.click('button[type=submit]')]);}
  await p.waitForTimeout(1500);if(await p.locator('#gate').isVisible()){await take('gate','#gate');await p.locator('#gate .btn').first().click();await p.waitForTimeout(2500);}
  const close=async()=>{await p.evaluate(()=>document.querySelectorAll('.win [aria-label="Close"],.win [aria-label="إغلاق"]').forEach(x=>x.click()));await p.waitForTimeout(250);};
  await close();await take('home','body');
  for(const id of IDS){await close();await p.evaluate(id=>AURORA_OPEN(id),id);await p.waitForTimeout(600);await p.waitForFunction(()=>[...document.querySelectorAll('.win')].some(e=>e.checkVisibility({opacityProperty:true,visibilityProperty:true})&&e.innerText.trim()),null,{timeout:15000}).catch(()=>{});await take(id,'.win');}
  await close();await p.evaluate(()=>{WIZ.reset();WIZ.open();});await p.waitForTimeout(500);
  for(let i=0;i<14;i++){const went=await p.evaluate(i=>{const t=[...document.querySelectorAll('.wz2 [data-wz2="goto"]')];if(!t[i])return 0;t[i].click();return 1;},i);if(!went)break;await take('wizard'+(i+1),'.win[data-id="setup"]');}
  /* toasts: the page's own toast(), with sentences from five of its call sites */
  await close();await p.evaluate(()=>{document.querySelectorAll('.toast').forEach(e=>e.remove());toast('Snapshot taken','All 6 apps, 09:42. It took under a second.');toast('Backups are on','First snapshot taken now. Daily from here on.');toast('Job J7 created','Chase the shipment. Planner 1 will plan the steps, and you can watch it in Now.');toast('Copied Gitea','It leaves the clipboard in 30 seconds. The copy is written to the Ledger.');toast('Scheduled','Weekly report runs every Monday. Next run Fri 11:00.');});
  await p.waitForTimeout(500);await take('toasts','.toast');}
 t.overScreens=Object.values(t.over).filter(a=>a.length).length;
 console.log('COUNT  '+k+': '+t.screens+' screens, untranslated strings '+t.left+', screens with an overflow '+t.overScreens+(lang==='ar'?'\nCOUNT  '+k+' per screen (untranslated/overflow): '+list.join(', '):''));
 ok(k+': no page errors',!t.errs.length,t.errs.slice(0,2).join(' | '));await c.close();}
for(const view of ['wide','phone']){const a=tot[view+' ar'],e=tot[view+' en'];const worse=Object.keys(a.over).filter(n=>a.over[n].length&&!(e.over[n]||[]).length);
 ok(view+': no screen overflows in Arabic that is clean in English',!worse.length,worse.map(n=>n+' ['+a.over[n].slice(0,3)+']').join(' | '));
 console.log('COUNT  '+view+': overflowing screens Arabic '+a.overScreens+', English '+e.overScreens+'; Arabic overflows: '+Object.entries(a.over).filter(x=>x[1].length).map(x=>x[0]+' ['+x[1].slice(0,2)+']').join(' | '));}
await b.close();console.log(fails+' failed');process.exit(fails?1:0);})().catch(e=>{console.log('FAIL  check stopped: '+e);process.exit(1);});
