/* Arabic in People, Groups, Agents, Meetings, Inbox, Calendar, Files, Projects, the Activity views (Live, Scheduled,
   Improved), and Search, at 360 px and 1280 by 800. env: BASE, PW (signs in through the served page), WHO.
   A Latin letter passes only inside a name on the closed list below, or a word the service sent as data. */
const {chromium}=require('playwright');
const B=process.env.BASE, PW=process.env.PW, WHO=process.env.WHO||'lena', SHOTS=process.argv[2]||'';
const WINDOWS=(process.env.ONLY||'people,groups,agents,meetings,inbox,calendar,files,projects,wall,flows,evolve,search').split(',');
const NAMES=['AgentVerse','LiveKit','AURORA','Buzz','@Yield Analyst','Yield Analyst','⌘K'];   // products, the agent's name, a key
let fails=0, total=0; const ok=(n,c,x='')=>{ if(!c) fails++; console.log((c?'PASS':'FAIL')+'  '+n+(x?'  ('+String(x).slice(0,+process.env.WIDE||900)+')':'')); };
const scan=(p,sel,names)=>p.evaluate(async([sel,names])=>{ const data=new Set();
  const take=v=>{ if(typeof v==='string') data.add(v); else if(v&&typeof v==='object') for(const [k,x] of Object.entries(v)) if(!['why','state','sorted_by','error','kind','type','role'].includes(k)) take(x); };
  const q=new URLSearchParams(location.search).get('desktop'); 
  for(const u of ['/team','/meetings','/files','/inbox','/calendar']){ try{ const r=await fetch(u+(q?'?desktop='+q:'')); if(!r.ok) continue; const j=await r.json();
      if(u==='/inbox') for(const m of j.items){ take([m.from,m.subject,m.body]); if(m.standin) take(m.source); } else if(u==='/calendar'){ take(j.people); for(const e of j.events) take([e.title,e.who]); }
      else if(u==='/files'){ for(const n of j.projects){ const x=await (await fetch(u+'?project='+encodeURIComponent(n)+(q?'&desktop='+q:''))).json(); take([n,(x.entries||[]).map(e=>e.name),x.text]); for(const e of x.entries||[]) if(!e.folder){ const y=await (await fetch(u+'?project='+encodeURIComponent(n)+'&path='+encodeURIComponent(e.name)+(q?'&desktop='+q:''))).json(); take(y.text); } } } else { take(j); for(const m of j.messages||[]) data.add(m.pubkey.slice(0,16)); } }catch(e){} }
  const left=[], over=[]; let seen=0;
  const shown=e=>e.checkVisibility({opacityProperty:true,visibilityProperty:true})&&e.getClientRects().length;
  const known=t=>{ let s=t; for(const n of names) s=s.split(n).join(''); return s; };
  /* data words are removed only where the page marks them as data, or the page's own dynamic sentence holds them */
  const dyn=[...data].filter(d=>d.length>2).sort((a,b)=>b.length-a.length);
  const latin=(t,marked)=>{ if(marked&&[...data].some(d=>d.includes(t.trim()))) return false; let s=known(t); if(marked||/[\u0600-\u06ff]/.test(s)) for(const d of dyn) s=s.split(d).join(''); return /[A-Za-z]/.test(s); };
  const root=document.querySelector(sel); if(!root||!shown(root)) return {seen:0,left:['window not shown'],over:[]};
  const scroller=e=>{ for(let a=e.parentElement;a&&a!==root.parentElement;a=a.parentElement) if(/auto|scroll|hidden|clip/.test(getComputedStyle(a).overflowX)) return a; return null; };
  const boxes=[];
  for(const e of [root,...root.querySelectorAll('*')]){ if(e.closest('script,style,svg')||!shown(e)) continue;
    const own=[...e.childNodes].filter(n=>n.nodeType===3&&n.nodeValue.trim()), marked=!!e.closest('[data-user]');
    for(const n of own){ seen++; if(latin(n.nodeValue,marked)) left.push(n.nodeValue.trim()); }
    if(!e.closest('[data-user],[data-langswitch]')) for(const a of ['placeholder','aria-label','title','data-tip']) if(e.hasAttribute(a)&&latin(e.getAttribute(a),false)) left.push('@'+e.getAttribute(a));
    const r=e.getBoundingClientRect(); if(r.width<2||r.height<2) continue;
    const who=e.tagName.toLowerCase()+(typeof e.className==='string'&&e.className?'.'+e.className.trim().split(/\s+/)[0]:'')+' "'+(e.textContent||'').trim().slice(0,24)+'"';
    const s=scroller(e), box=s&&s.getBoundingClientRect(), cs=getComputedStyle(e);
    if(!s&&(r.left<-1.5||r.right>innerWidth+1.5)) over.push('off screen '+who);
    else if(s&&(r.left<box.left-1.5||r.right>box.right+1.5)&&!/auto|scroll/.test(getComputedStyle(s).overflowX)&&cs.textOverflow!=='ellipsis'&&cs.position!=='absolute') over.push('clipped '+who);
    if(own.length&&e.clientWidth>0&&e.scrollWidth>e.clientWidth+1&&cs.textOverflow!=='ellipsis'&&!/INPUT|SELECT|TEXTAREA/.test(e.tagName)) over.push('words wider than box '+who);
    if((own.length||/^(INPUT|BUTTON|SELECT|TEXTAREA)$/.test(e.tagName))&&cs.position!=='absolute') { const rects=[]; if(own.length) for(const n of own){ const g=document.createRange(); g.selectNodeContents(n); rects.push(...g.getClientRects()); } else rects.push(r);
      for(const c of rects) if(c.width>1&&c.height>1) boxes.push({c,e,who}); } }
  /* two different pieces of text or controls drawn over each other */
  for(let i=0;i<boxes.length;i++) for(let j=i+1;j<boxes.length;j++){ const a=boxes[i], b=boxes[j]; if(a.e===b.e||a.e.contains(b.e)||b.e.contains(a.e)) continue;
    const w=Math.min(a.c.right,b.c.right)-Math.max(a.c.left,b.c.left), h=Math.min(a.c.bottom,b.c.bottom)-Math.max(a.c.top,b.c.top);
    if(w>2&&h>Math.min(a.c.height,b.c.height)*.35) over.push('overlap '+a.who+' with '+b.who); }
  if(document.documentElement.scrollWidth>innerWidth+1) over.push('page scrolls sideways '+document.documentElement.scrollWidth);
  return {seen,left:[...new Set(left)],over:[...new Set(over)]}; },[sel,names]);
(async()=>{
 const b=await chromium.launch({args:['--no-proxy-server']});
 for(const [view,vp] of [['wide',{width:1280,height:800}],['narrow',{width:360,height:740}]]){
  const c=await b.newContext({viewport:vp}), p=await c.newPage(), errs=[], outside=[];
  p.on('pageerror',e=>errs.push(String(e).slice(0,160))); p.on('request',r=>{ const u=r.url(); if(!u.startsWith('data:')&&!u.startsWith('blob:')&&new URL(u).host!==new URL(B).host) outside.push(u); });
  await p.goto(B+'/'); if(PW){ await p.fill('[name=username]',WHO); await p.fill('[name=password]',PW); await Promise.all([p.waitForNavigation(),p.click('button[type=submit]')]); }
  await p.waitForTimeout(1200); await p.evaluate(()=>window.AURORA_LANG.set('ar'));
  if(await p.locator('#gate').isVisible()){ await p.locator('#gate .btn').first().click(); await p.waitForTimeout(2200); }
  const check=async(name,sel)=>{ await p.waitForTimeout(350); const r=await scan(p,sel,NAMES); total+=r.left.length;
    ok(view+' '+name+': shown, no Latin-letter UI string', r.seen>0&&!r.left.length, r.left.length?r.left.length+' left: '+r.left.join(' | '):r.seen+' text runs');
    ok(view+' '+name+': no overflow, no overlap', !r.over.length, r.over.join(' | '));
    if(SHOTS) await p.screenshot({path:SHOTS+'/ar_'+view+'_'+name.replace(/\W+/g,'_')+'.png'}); };
  for(const id of WINDOWS){
   await p.evaluate(()=>document.querySelectorAll('.win [aria-label="Close"],.win [aria-label="إغلاق"]').forEach(x=>x.click())); await p.waitForTimeout(400);
   if(id==='search'){ await p.locator('#openCmd').evaluate(e=>e.click()); await p.waitForTimeout(900); await check('search','#en-srch'); await p.locator('#en-srch [data-ens="close"]').evaluate(e=>e.click()); continue; }
   await p.evaluate(id=>AURORA_OPEN(id),id); const W='.win[data-id="'+id+'"]'; await p.locator(W).waitFor({state:'visible',timeout:20000}).catch(()=>{}); await p.waitForTimeout(2600); await check(id,W);
   const click=async s=>{ const l=p.locator(W+' '+s).first(); if(!await l.count()) return false; await l.evaluate(e=>e.click()); await p.waitForTimeout(1200); return true; };
   if(id==='groups'){ if(await click('[data-t="group"]')) await check('groups chosen',W); }
   if(id==='calendar'){ await p.locator(W+' [data-pl-who]').first().evaluate(e=>e.click()).catch(()=>{}); if(await click('[data-pl-find]')) await check('calendar times found',W);
     await p.locator(W+' [data-pl-title]').fill(''); if(await click('[data-pl-book]')) await check('calendar booking refused',W); }
   if(id==='files'){ const last=p.locator(W+' [data-pl-project]').last(); if(await last.count()){ await last.evaluate(e=>e.click()); await p.waitForTimeout(1200); await check('files other project',W); }
     const rows=p.locator(W+' [data-pl-item] [data-pl-path]'); const n=await rows.count(); for(let i=0;i<n;i++){ if((await rows.nth(i).textContent()).includes('.')){ await rows.nth(i).evaluate(e=>e.click()); await p.waitForTimeout(1200); await check('files one file',W); break; } } }
  }
  ok(view+' no page error, no outside request', !errs.length&&!outside.length, errs.concat(outside).slice(0,3).join(' | '));
  ok(view+' right to left', await p.evaluate(()=>document.documentElement.dir==='rtl'));
  await c.close(); }
 await b.close(); console.log('COUNT  Latin-letter UI strings over every screen checked: '+total); console.log(fails+' failed'); process.exit(fails?1:0);
})().catch(e=>{ console.log('FAIL  check stopped: '+e); process.exit(1); });
