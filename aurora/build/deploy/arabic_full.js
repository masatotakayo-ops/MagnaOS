/* Every served window and panel in Arabic, on the live stack (or a test server): no Latin-letter UI string
   (proper names and identifiers below excepted), right to left, no overflow or overlap, at 320, 360, and 1280.
   env BASE, PW, WHO (default omar), VIEWS, ONLY (window ids), MODE=setup (the wizard page, before a workspace), OUT. */
const {chromium}=require('playwright'); const fs=require('fs');
const B=process.env.BASE, PW=process.env.PW, WHO=process.env.WHO||'omar', OUT=process.env.OUT||'/tmp', MODE=process.env.MODE||'';
const VIEWS=(process.env.VIEWS||'tiny,narrow,wide').split(',');
const SIZE={wide:{width:1280,height:800},narrow:{width:360,height:740},tiny:{width:320,height:640}};
/* PROPER NAMES that may stay in Latin letters: products, vendors, models, people, the workspace and its desktops,
   the two agents. Nothing else: not a UI word. */
const NAMES=['AURORA','AgentVerse','Keycloak','LiveKit','Buzz','Ledger-','NOCA','OpenShell','Freefall','Skyfall','Hover','Tauri','Tailscale','MagicDNS','Microsoft Teams','Teams','Zoom','Webex','Microsoft','Google','Outlook','Grafana','Nextcloud','Ollama','Postgres','Redis','Docker','VS Code','Entra ID','Active Directory','NVIDIA','Yield Analyst','Acme Robotics','Omar Haddad','Lena Fischer','Moe Schulz','Ada Byrne','Vic Stone','Omar','Lena','Moe','Ada','Vic','Plant','Finance','Sam','gpt-oss-120b','qwen3-235b','llama-3.3-70b','llama-3.2-3b','nemotron-super','qwen3-8b','stand-in-large','Inter','DejaVu','AI','HUMAIN','AURORA OS','MCP','Ctrl','⌘K','Finance leads','Quality','pete','G','nobody','Fabline','NVIDIA L40S','Hermes','Sentinel','Codex','Claude Code','Claude','ChatGPT','Gemini CLI','pi','Antigravity CLI','Oh My Pi','Paperless-ngx','Vaultwarden','Uptime Kuma','n8n','n8','Immich','Open WebUI','Exchange','Gmail','Google Workspace','Ne','Pa','Va','Up','Gr','Im','Op','Qwen3 235B','gpt-oss 120B','Llama 3.3 70B','Whisper large v3','HTTPS','NVMe','QR','NAS','Line 4 analytics','aurora-cell','K7Q4 92XM','R3JD 58TW','GB','TB','Gb','ms','UTC','Personal'];
/* IDENTIFIERS: addresses, file names, paths, commands, ids of jobs and decisions, hashes, user names, keys */
const IDS_RE=[/https?:\/\/\S+/g,/\b[\w.+-]+@[\w-]+(\.[\w-]+)+/g,/\b[\w-]+\.(txt|json|md|py|csv|pdf|log|yaml|jsonl|xlsx|docx)\b/gi,/(^|\s)\/[\w\/.-]+/g,/\b[0-9a-f]{8,}\b/g,/\b[JDM]-?\d+\b/g,/\b(omar|lena|moe|ada|vic)\b/g,/\b(yield-analyst|plant-standup|line3|write_file)\b/g,/@[\w-]+/g,/\b[\w-]+\.example\b/g,/\b[\w-]+(\.[\w-]+)*\.ts\.net\b/g,/\blogin\.tailscale\.com\/\S+/g];
const scan=(p,id)=>p.evaluate(id=>{ const root=/^[#.]/.test(id)?document.querySelector(id):id==='_desk'?document.body:(document.querySelector('.win[data-id="'+id+'"]')||[...document.querySelectorAll('.win')].pop()); if(!root) return {missing:1,bad:[],latin:0};
  const shown=e=>e.checkVisibility({opacityProperty:true,visibilityProperty:true});
  const rootBox=root.getBoundingClientRect(), bad={}, rows=[]; let latin=0, cut=0;
  const stuck=e=>{ for(let a=e;a&&a!==root;a=a.parentElement) if(getComputedStyle(a).position==='sticky') return a; return null; };
  const scroller=e=>{ for(let a=e;a&&a!==document.body;a=a.parentElement) if(a.scrollHeight>a.clientHeight+4&&/auto|scroll/.test(getComputedStyle(a).overflowY)) return a; return null; };
  const slid=e=>{ const a=scroller(e); return !!a&&a.scrollTop>1; };
  const atEnd=e=>{ const a=scroller(e); return !a||a.scrollTop>=a.scrollHeight-a.clientHeight-2; };
  /* a sticky bar may sit on text that can still be scrolled out from under it: a top bar once scrolled, a bottom bar before the end */
  const under=(bar,e)=>getComputedStyle(bar).bottom!=='auto'?!atEnd(e):slid(e);
  const opaque=(t,e)=>{ for(let a=t;a&&!a.contains(e);a=a.parentElement){ const s=getComputedStyle(a); if(/^(BUTTON|INPUT|SELECT|TEXTAREA|IMG|CANVAS|VIDEO)$/.test(a.tagName)) return true; const m=s.backgroundColor.match(/[\d.]+/g); if(m&&(m.length<4||+m[3]>.6)) return true; if(a.tagName==='svg') return true; } return false; };
  const add=(k,t)=>{ (bad[k]||(bad[k]=[])).push(t); };
  const who=e=>e.tagName.toLowerCase()+(typeof e.className==='string'&&e.className?'.'+e.className.trim().split(/\s+/).join('.'):'');
  const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT); let n;
  while((n=w.nextNode())){ const e=n.parentElement; if(!n.nodeValue.trim()||e.closest('script,style,svg,option,.sr-only')||!shown(e)) continue;
    if(/[A-Za-z]{2}/.test(n.nodeValue)&&!e.closest('[data-user]')) latin++;
    /* the part of each line a person can see: cut by every clipping or scrolling box above it */
    let L=0,R=innerWidth,Tp=0,Bt=innerHeight, sx=false, ell=false, pos=false;
    for(let a=e;a&&a!==root.parentElement;a=a.parentElement){ const s=getComputedStyle(a); if(s.textOverflow==='ellipsis'&&s.overflowX!=='visible') ell=true; if(s.clip!=='auto'||s.clipPath!=='none') pos=true;
      if(a!==e||s.display!=='inline'){ if(s.overflowX!=='visible'){ const b=a.getBoundingClientRect(); if(b.width<3){pos=true;} L=Math.max(L,b.left); R=Math.min(R,b.right); if(/auto|scroll/.test(s.overflowX)&&a.scrollWidth>a.clientWidth+1) sx=true; }
        if(s.overflowY!=='visible'){ const b=a.getBoundingClientRect(); Tp=Math.max(Tp,b.top); Bt=Math.min(Bt,b.bottom); } } }
    let pic=false; for(let a=e;a&&a!==root;a=a.parentElement) if(a.offsetWidth>0&&a.getBoundingClientRect().width/a.offsetWidth<.7) pic=true; if(pic) continue;
    if(pos||e.closest('.sx-vh')||e.getBoundingClientRect().right<-500) continue;
    let h=e; while(h!==root&&getComputedStyle(h).display.startsWith('inline')) h=h.parentElement;
    const hb=h.getBoundingClientRect(), g=document.createRange();
    const re=/\S+/g; let m; while((m=re.exec(n.nodeValue))){ g.setStart(n,m.index); g.setEnd(n,m.index+m[0].length); const rs=[...g.getClientRects()].filter(r=>r.width>.5); if(!rs.length) continue;
      const word=m[0].slice(0,30), path=who(h.parentElement||h)+'>'+who(h);
      if(rs.length>1&&rs[1].top>rs[0].top+4&&!/[\/\-.@_:]/.test(m[0])) add('broken',word+' in '+path);
      for(const r of rs){ if(r.bottom<=Tp+1||r.top>=Bt-1) continue;
        const out=Math.max(r.right-Math.min(R,hb.right),Math.max(L,hb.left)-r.left);
        if(out>2&&ell) cut++;
        if(out>2&&!sx&&!ell) add('outside',word+' +'+Math.round(out)+' in '+path);
        const x0=Math.max(r.left,L),x1=Math.min(r.right,R),y0=Math.max(r.top,Tp),y1=Math.min(r.bottom,Bt); if(x1-x0>1&&y1-y0>1){ rows.push({x0,x1,y0,y1,e,word,path});
          /* something that is not the word's own element is painted over its middle (a button, a box, a picture) */
          if(y1-y0>(r.bottom-r.top)*.9&&x1-x0>(r.right-r.left)*.9){ const t=document.elementFromPoint((x0+x1)/2,(y0+y1)/2);
            if(t&&t!==e&&!e.contains(t)&&!t.contains(e)&&getComputedStyle(e).pointerEvents!=='none'){
              if(root.contains(t)){ if(opaque(t,e)&&!(stuck(t)&&!stuck(e)&&under(stuck(t),e))) add('covered',word+' by '+who(t)+' in '+path); }
              /* the floating bar, dock, or top bar over the window's last lines, which nobody can scroll out from under it */
              else if(atEnd(e)&&!t.closest('.win')&&(y0+y1)/2>innerHeight/2&&opaque(t,e)) add('behind',word+' by '+who(t)+' in '+path); } } } } } }
  /* two words drawn on each other: both on top at the shared point, more than a touch */
  rows.sort((a,b)=>a.y0-b.y0);
  for(let i=0;i<rows.length;i++) for(let j=i+1;j<rows.length&&rows[j].y0<rows[i].y1;j++){ const a=rows[i],b=rows[j]; if(a.e===b.e) continue;
    { const sa=stuck(a.e), sb=stuck(b.e); if(!!sa!==!!sb&&under(sa||sb,sa?b.e:a.e)) continue; }
    const x=Math.min(a.x1,b.x1)-Math.max(a.x0,b.x0), y=Math.min(a.y1,b.y1)-Math.max(a.y0,b.y0);
    if(x<=3||y<=Math.min(a.y1-a.y0,b.y1-b.y0)*.4) continue;
    const t=document.elementFromPoint(Math.max(a.x0,b.x0)+x/2,Math.max(a.y0,b.y0)+y/2); if(!t||!(t===a.e||t===b.e||a.e.contains(t)||b.e.contains(t))) continue;
    add('overlap',a.word+' x '+b.word+' in '+a.path+' and '+b.path); }
  const cs=[...root.querySelectorAll('button,input,select,textarea,a[href]')].filter(e=>shown(e)&&!e.closest('.sx-vh')).map(e=>{ const r=e.getBoundingClientRect(); let L=Math.max(r.left,0),R=Math.min(r.right,innerWidth),T=Math.max(r.top,0),Bt=Math.min(r.bottom,innerHeight);
      for(let a=e.parentElement;a&&a!==root.parentElement;a=a.parentElement){ const s=getComputedStyle(a); if(s.overflowX!=='visible'||s.overflowY!=='visible'){ const b=a.getBoundingClientRect(); L=Math.max(L,b.left); R=Math.min(R,b.right); T=Math.max(T,b.top); Bt=Math.min(Bt,b.bottom); } } return {e,L,R,T,Bt}; }).filter(c=>c.R-c.L>8&&c.Bt-c.T>8);
  for(let i=0;i<cs.length;i++) for(let j=i+1;j<cs.length;j++){ const a=cs[i],b=cs[j]; if(a.e.contains(b.e)||b.e.contains(a.e)) continue;
    const x=Math.min(a.R,b.R)-Math.max(a.L,b.L), y=Math.min(a.Bt,b.Bt)-Math.max(a.T,b.T); if(x<=4||y<=4) continue;
    if(a.e.parentElement===b.e.parentElement&&[a.e,b.e].some(e=>getComputedStyle(e).position==='absolute')) continue;
    const sa=stuck(a.e), sb=stuck(b.e); if(!!sa!==!!sb&&under(sa||sb,sa?b.e:a.e)) continue;
    const t=document.elementFromPoint(Math.max(a.L,b.L)+x/2,Math.max(a.T,b.T)+y/2); if(!t||!(a.e.contains(t)||b.e.contains(t))) continue;
    const nm=c=>who(c.e)+'['+(c.e.textContent.trim()||c.e.getAttribute('aria-label')||'').slice(0,20)+']'; add('controls',nm(a)+' x '+nm(b)+' '+Math.round(x)+'x'+Math.round(y)); }
  /* a box a person types into must be wide enough to read what is typed */
  for(const e of root.querySelectorAll('input:not([type=checkbox]):not([type=radio]):not([type=range]):not([type=hidden]):not([type=color]):not([type=file]):not([type=number]),textarea')){ const r=e.getBoundingClientRect(); if(shown(e)&&r.width>0&&r.width<90&&!e.closest('.sx-vh')&&!e.maxLength.toString().match(/^[1-6]$/)) add('squeezed',(e.placeholder||e.getAttribute('aria-label')||e.className)+' '+Math.round(r.width)+'px in '+who(e)); }
  if(id!=='_desk'&&rootBox.left<-1.5||rootBox.right>innerWidth+1.5) add('offscreen','window '+Math.round(rootBox.left)+'..'+Math.round(rootBox.right));
  if(document.documentElement.scrollWidth>innerWidth+1) add('offscreen','page scrolls '+document.documentElement.scrollWidth);
  for(const k in bad) bad[k]=[...new Set(bad[k])];
  return {bad,latin,words:rows.length,cut}; },id);
/* scan the window at every scroll position of every box that scrolls up and down, so words below the fold count too */
const sweep=async(p,id)=>{ const out=await scan(p,id); if(out.missing) return out; let at=1; out.screens=1;
  for(;at<14;at++){ const moved=await p.evaluate(({id,at})=>{ const root=/^[#.]/.test(id)?document.querySelector(id):id==='_desk'?document.body:(document.querySelector('.win[data-id="'+id+'"]')||[...document.querySelectorAll('.win')].pop()); let m=0;
      for(const e of [root,...root.querySelectorAll('*')]) if(e.scrollHeight>e.clientHeight+4&&/auto|scroll/.test(getComputedStyle(e).overflowY)){ const to=Math.min(at*Math.floor(e.clientHeight*.8),e.scrollHeight-e.clientHeight); if(to>e.scrollTop+1){ e.scrollTop=to; m++; } }
      return m; },{id,at}); if(!moved) break; await p.waitForTimeout(60); const s=await scan(p,id); out.screens++; out.latin=Math.max(out.latin,s.latin); out.cut+=s.cut||0;
    for(const k in s.bad) out.bad[k]=[...new Set((out.bad[k]||[]).concat(s.bad[k]))]; }
  return out; };
const nameRe=new RegExp('(?<![A-Za-z])('+[...NAMES].sort((a,b)=>b.length-a.length).map(n=>n.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|')+')(?![A-Za-z])','g');
const bare=s=>{ let t=s.replace(nameRe,' '); for(const r of IDS_RE) t=t.replace(r,' '); return t; };
/* every string a person can see or hear inside root: painted text, the chosen and offered options, attributes */
const strings=(p,root)=>p.evaluate(root=>{ const out=[], data=[]; const shown=e=>e.checkVisibility({opacityProperty:true,visibilityProperty:true})&&e.getClientRects().length>0;
  for(const R of document.querySelectorAll(root)) for(const e of [R,...R.querySelectorAll('*')]){
    if(e.closest('script,style,template,[data-langswitch]')) continue; if(e.tagName==='OPTION'){ const s=e.closest('select'); if(!s||!shown(s)) continue; } else if(!shown(e)) continue;
    const got=[]; if(parseFloat(getComputedStyle(e).fontSize)>0||e.tagName==='OPTION'){ for(const n of e.childNodes) if(n.nodeType===3&&n.nodeValue.trim()) got.push(n.nodeValue.trim()); }
    for(const a of ['placeholder','aria-label','title','data-tip','alt']) if(e.getAttribute(a)) got.push(e.getAttribute(a));
    if((e.tagName==='INPUT'&&/^(text|search|button|submit|)$/.test(e.getAttribute('type')||'')||e.tagName==='TEXTAREA')&&e.value) got.push(e.value);
    for(const t of got) (e.closest('[data-user]')?data:out).push(t.replace(/\s+/g,' ')); }
  return {out,data}; },root);
(async()=>{ const b=await chromium.launch({args:['--no-proxy-server']}); const errs=[]; let fails=0;
 const ok=(n,c,x='')=>{ if(!c) fails++; console.log((c?'PASS':'FAIL')+'  '+n+(x!==''?'  ('+String(x).slice(0,900)+')':'')); };
 const all={}, latin=new Map(), dataLatin=new Set();
 for(const view of VIEWS){ const tot={surfaces:0,strings:0,arabic:0,latin:0,layout:0,ltr:0}; const faults=[];
  const c=await b.newContext({viewport:SIZE[view],reducedMotion:'reduce'}); const p=await c.newPage(); p.setDefaultTimeout(20000);
  p.on('pageerror',e=>errs.push(String(e).slice(0,160)));
  await p.addInitScript(()=>{ try{ localStorage.setItem('aurora.lang','ar'); }catch(e){}
    window.__toasts=[]; new MutationObserver(l=>{ for(const m of l) for(const n of m.addedNodes) if(n.nodeType===1&&n.classList.contains('toast')) setTimeout(()=>window.__toasts.push(n.innerText),60); }).observe(document,{childList:true,subtree:true}); });
  const take=async(name,root,layout)=>{ const s=await strings(p,root); if(!s.out.length&&!s.data.length) return; tot.surfaces++;
    for(const t of s.out){ tot.strings++; if(/[\u0600-\u06FF]/.test(t)) tot.arabic++; if(/[A-Za-z]/.test(bare(t))){ tot.latin++; if(!latin.has(t)) latin.set(t,view+' '+name); } }
    for(const t of s.data) if(/[A-Za-z]/.test(bare(t))) dataLatin.add(t);
    if(await p.evaluate(()=>document.documentElement.dir!=='rtl'||[...document.querySelectorAll('.win')].some(w=>getComputedStyle(w).direction!=='rtl'))) { tot.ltr++; faults.push(name+': not right to left'); }
    if(layout){ const r=await sweep(p,layout); for(const [k,a] of Object.entries(r.bad)){ tot.layout+=a.length; faults.push(name+' '+k+': '+a.slice(0,3).join('; ')); } }
    if(process.env.SHOTS) await p.screenshot({path:process.env.SHOTS+'/'+view+'_'+name.replace(/[^\w-]+/g,'_')+'.png'}); };
  const close=async()=>{ await p.evaluate(()=>document.querySelectorAll('.win [data-close],.win [aria-label="Close"],.win [aria-label="إغلاق"]').forEach(x=>x.click())); await p.waitForTimeout(350); };
  if(MODE==='setup'){
    await p.goto(B+'/setup'); await p.waitForFunction(()=>window.__setupReady,null,{timeout:30000}); await p.waitForTimeout(800);
    await take('wizard page','body','_desk');
    const n=await p.evaluate(()=>document.querySelectorAll('.wz2 [data-wz2="goto"]').length);
    for(let i=0;i<n;i++){ await p.evaluate(i=>document.querySelectorAll('.wz2 [data-wz2="goto"]')[i]?.click(),i); await p.waitForTimeout(350); await take('wizard step '+(i+1),'.win[data-id="setup"]','setup'); }
  } else {
    await p.goto(B+'/'); if(PW){ await p.waitForTimeout(600); await take('sign-in','body','_desk');
      await p.fill('[name=username]','nobody'); await p.fill('[name=password]','wrong-password'); await p.click('button[type=submit]'); await p.waitForTimeout(2500); await take('sign-in refused','body','_desk');
      await p.fill('[name=username]',WHO); await p.fill('[name=password]',PW); await Promise.all([p.waitForNavigation(),p.click('button[type=submit]')]); }
    await p.waitForSelector('#wkB',{state:'attached'}); await p.waitForTimeout(1500);
    if(await p.locator('#gate').isVisible()){ await take('gate','#gate','_desk'); await p.locator('#gate .btn').first().click(); await p.waitForTimeout(2200); }
    await close(); await p.waitForTimeout(1500); await take('home','body','_desk');
    /* the sentences the served bridge shows as passing notices, through the page's own toast() */
    await p.evaluate(()=>{ const s={server:true,quiet:true}; toast('AURORA is unavailable','Your request may not have reached the service. Look in Work when it answers again.',s); toast('AURORA is unavailable','Nothing was sent. Try again when it answers.',s); toast('AURORA refused','only an admin changes this',s); toast('Replan','The checker could not confirm J1. Fix the evidence, then say run it again.',s); });
    await p.waitForTimeout(700); if(await p.locator('.toast').count()){ await take('toasts','.toast','#toasts'); } else ok(view+' toasts appear',false); await p.evaluate(()=>document.querySelectorAll('.toast').forEach(e=>e.remove()));
    const ids=process.env.ONLY?process.env.ONLY.split(','):await p.evaluate(()=>window.AURORA_APPS());
    for(const id of ids){ await close(); await p.evaluate(id=>window.AURORA_OPEN(id),id); await p.waitForTimeout(/admincenter|settings|people|groups|agents|meetings|huddles|inbox|calendar|files|convos|projects|vscode/.test(id)?1500:500);
      const W=await p.evaluate(id=>document.querySelector('.win[data-id="'+id+'"]')?id:[...document.querySelectorAll('.win')].pop()?.dataset.id,id); if(!W){ ok(view+' window '+id+' opens',false); continue; }
      const root='.win[data-id="'+W+'"]'; await take(id,root,W); all[id]=1;
      /* a window whose body is blank is a fault too: it shows something of its own, or says it is not connected */
      if(!await p.evaluate(sel=>{ const wc=document.querySelector(sel+' .wc'); if(!wc) return true; if(getComputedStyle(wc,'::after').content.length>6) return true;
          return [...wc.querySelectorAll('*')].some(e=>!e.closest('.au-side,.wb')&&e.checkVisibility({visibilityProperty:true})&&parseFloat(getComputedStyle(e).fontSize)>0&&e.getClientRects().length&&[...e.childNodes].some(n=>n.nodeType===3&&n.nodeValue.trim())); },root)){ tot.layout++; faults.push(id+': the window body is blank'); }
      /* the pages inside: Settings categories, Admin sections, and the side list of the workspace window (once) */
      const inner={settings:'.st-si',admincenter:'.adc-ni',work:'.au-it'}[id];
      if(inner){ const n=await p.locator(root+' '+inner).count(); for(let i=0;i<n;i++){ const moved=await p.evaluate(([s,i])=>{ const e=document.querySelectorAll(s)[i]; if(!e) return 0; e.click(); return 1; },[root+' '+inner,i]); if(!moved) continue; await p.waitForTimeout(700);
          const now=await p.evaluate(()=>[...document.querySelectorAll('.win')].pop()?.dataset.id); if(now) await take(id+' page '+i,'.win[data-id="'+now+'"]',now); } } }
    await close();
    for(const [name,sel,root] of [['bell','#bellB','#bellP'],['search','#openCmd','#en-srch'],['desktop menu','#wkB','.wk-m'],['widgets','#addW',''],['clock','#clock','']]){ if(!await p.locator(sel).isVisible()) continue; await p.locator(sel).click({timeout:4000}).catch(()=>{}); await p.waitForTimeout(800); const panel=root&&await p.locator(root).isVisible()?root:await p.evaluate(()=>[...document.querySelectorAll('.win')].pop()?.dataset.id||''); await take('panel '+name,'body',panel||undefined); await p.keyboard.press('Escape'); await p.waitForTimeout(400); await close(); }
    await p.keyboard.press('Control+k'); await p.waitForTimeout(600); await take('command bar','body','#cmd'); await p.keyboard.press('Escape'); await p.waitForTimeout(400);
    if(await p.locator('#modeB').isVisible()){ await close(); await p.click('#modeB'); await p.waitForTimeout(2000); await close(); await take('simple mode','body','_desk'); await p.click('#modeB').catch(()=>{}); await p.waitForTimeout(1200); await close(); }
    for(const t of await p.evaluate(()=>window.__toasts)) for(const line of t.split('\n')){ if(/[A-Za-z]/.test(bare(line))&&!latin.has(line)) latin.set(line,view+' toast'); }
  }
  console.log('COUNT  '+view+': '+JSON.stringify(tot));
  ok(view+': '+tot.surfaces+' surfaces, right to left, 0 Latin-letter UI strings',tot.surfaces>0&&!tot.latin&&!tot.ltr,tot.latin+' Latin, '+tot.ltr+' left to right');
  ok(view+': no overflow, overlap, covered or squeezed words',!tot.layout,tot.layout+': '+faults.slice(0,8).join(' | '));
  fs.writeFileSync(OUT+'/faults_'+(MODE||'main')+'_'+view+'.json',JSON.stringify(faults,null,1));
  await c.close(); }
 ok('no page errors',!errs.length,errs.slice(0,3).join(' | '));
 fs.writeFileSync(OUT+'/latin_'+(MODE||'main')+'_'+VIEWS.join('-')+'.json',JSON.stringify([...latin],null,1));
 console.log('COUNT  windows opened '+Object.keys(all).length+', distinct untranslated UI strings '+latin.size+', distinct Latin data strings (marked data-user) '+dataLatin.size);
 fs.writeFileSync(OUT+'/data_'+(MODE||'main')+'.json',JSON.stringify([...dataLatin],null,1));
 await b.close(); console.log(fails+' failed'); process.exit(fails?1:0); })().catch(e=>{ console.log('FAIL  stopped: '+e.message.slice(0,500)); process.exit(1); });
