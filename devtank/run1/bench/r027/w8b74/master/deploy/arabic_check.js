/* Chromium against the single test server (local.py) or the staging stack (live.sh).
   argv: [shots-folder]. env: BASE, TOKS (local) or PW (live: signs in through the served page). */
const {chromium}=require('playwright');
const B=process.env.BASE, T=process.env.TOKS&&JSON.parse(process.env.TOKS), PW=process.env.PW, SHOTS=process.argv[2]||'';
const REQ='Chase the delayed shipment in line3_shipment.json with SolderCo and tell Plant leads';
const VIEWS=Object.fromEntries((process.env.VIEWS||'wide:1280x800,narrow:360x740').split(',').map(s=>{ const [n,d]=s.split(':'), [w,h]=d.split('x').map(Number); return [n,{width:w,height:h}]; }));
let fails=0; const ok=(n,c,x='')=>{ if(!c) fails++; console.log((c?'PASS':'FAIL')+'  '+n+(x?'  ('+String(x).slice(0,1500)+')':'')); };
/* what may stay in Latin letters: the product and vendor names, ids, the key hint, the desktop's own name, the switch */
const NAMES=/acmerobotics\.example|Acme Robotics|plant-leads|Plant leads|Line two|Yield Analyst|Buzz|AURORA( OS)?|Microsoft|Google|fabline\.example|Plant|\b[JD]\d+\b|⌘K|\bEN\b|\bG\b|\bAU\b|\bFabline\b|\b[0-9a-f]{12,}\b/g;
const scan=(p,sel)=>p.evaluate(([sel,names])=>{ const re=new RegExp(names,'g'), left=[], over=[]; let seen=0;
  const shown=e=>e.checkVisibility({opacityProperty:true,visibilityProperty:true})&&e.getClientRects().length;
  const latin=t=>/[A-Za-z]/.test(t.replace(re,''));
  const scroller=(e,root)=>{ for(let a=e.parentElement;a&&a!==root.parentElement;a=a.parentElement) if(/auto|scroll|hidden|clip/.test(getComputedStyle(a).overflowX)) return a; return null; };
  const roots=[...document.querySelectorAll(sel)].filter(shown);
  for(const root of roots){
   for(const e of [root,...root.querySelectorAll('*')]){ if(e.closest('script,style,svg')||!shown(e)) continue;
    for(const n of e.childNodes) if(n.nodeType===3&&n.nodeValue.trim()){ seen++; if(!e.closest('[data-user]')&&latin(n.nodeValue)) left.push(n.nodeValue.trim()); }
    if(!e.closest('[data-user],[data-langswitch]')) for(const a of ['placeholder','aria-label','title','data-tip']) if(e.hasAttribute(a)&&latin(e.getAttribute(a))) left.push('@'+e.getAttribute(a));
    const r=e.getBoundingClientRect(); if(r.width<2||r.height<2) continue;
    const who=e.tagName.toLowerCase()+(e.id?'#'+e.id:'')+(typeof e.className==='string'&&e.className?'.'+e.className.trim().split(/\s+/)[0]:'')+' "'+(e.textContent||'').trim().slice(0,24)+'"';
    const s=scroller(e,root), box=s&&s.getBoundingClientRect();
    /* off the screen, and no scrolling or clipping box inside this screen explains it */
    if(!s&&(r.left<-1.5||r.right>innerWidth+1.5)) over.push('off screen '+who+' '+Math.round(r.left)+'..'+Math.round(r.right));
    /* past a scrolling or clipping box that is not a carousel: cut off */
    else if(s&&(r.left<box.left-1.5||r.right>box.right+1.5)&&getComputedStyle(s).overflowX!=='auto'&&getComputedStyle(s).overflowX!=='scroll'&&getComputedStyle(e).textOverflow!=='ellipsis'&&getComputedStyle(e).position!=='absolute') over.push('clipped '+who);
    /* its own words do not fit in it */
    if([...e.childNodes].some(n=>n.nodeType===3&&n.nodeValue.trim())&&e.clientWidth>0&&e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).textOverflow!=='ellipsis') over.push('words wider than box '+who); } }
  /* every drawn line of words stays inside the box that holds it (inline words are not seen by the rules above) */
  for(const root of roots){ const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT); let n; while((n=w.nextNode())){ const e=n.parentElement; if(!n.nodeValue.trim()||e.closest('script,style,svg')||!shown(e)) continue;
    let h=e; while(h!==root&&getComputedStyle(h).display.startsWith('inline')) h=h.parentElement;
    let cut=false; for(let a=e;a;a=a===h?null:a.parentElement){ const cs=getComputedStyle(a); if(cs.textOverflow==='ellipsis'||/auto|scroll/.test(cs.overflowX)) cut=true; }
    if(cut) continue; const g=document.createRange(); g.selectNodeContents(n); const box=h.getBoundingClientRect();
    for(const r of g.getClientRects()) if(r.width>1&&box.width>1&&(r.left<box.left-2||r.right>box.right+2)){ over.push('line sticks out "'+n.nodeValue.trim().slice(0,30)+'" by '+Math.round(Math.max(box.left-r.left,r.right-box.right))); break; } } }
  if(document.documentElement.scrollWidth>innerWidth+1) over.push('page scrolls sideways '+document.documentElement.scrollWidth);
  return {roots:roots.length,seen,left:[...new Set(left)],over:[...new Set(over)]}; },[sel,NAMES.source]);

async function person(b,view,name,lang){
 const c=await b.newContext({viewport:VIEWS[view],extraHTTPHeaders:T?{Authorization:'Bearer '+T[name]}:{}});
 const p=await c.newPage(); p.errs=[]; p.outside=[]; p.fonts=[];
 p.on('pageerror',e=>p.errs.push(String(e).slice(0,160))); p.on('console',m=>{ if(m.type()==='error') p.errs.push(m.text().slice(0,160)); });
 p.on('request',r=>{ const u=r.url(); if(!u.startsWith('data:')&&!u.startsWith('blob:')&&new URL(u).host!==new URL(B).host) p.outside.push(u); });
 p.on('response',r=>{ if(r.url().includes('DejaVu')) p.fonts.push(r.status()+' '+r.url().split('/').pop()); });
 await p.goto(B+'/');
 if(!T){ await p.fill('[name=username]',name); await p.fill('[name=password]',PW); await Promise.all([p.waitForNavigation(),p.click('button[type=submit]')]); }
 await p.waitForTimeout(1200);
 if(lang==='ar'){ await p.locator('[data-langswitch]').first().evaluate(e=>{ if(window.AURORA_LANG.get()!=='ar') e.click(); }); }
 return p; }
const gateIn=async p=>{ if(await p.locator('#gate').isVisible()){ await p.locator('#gate .btn').first().click(); await p.waitForTimeout(2200); } };
/* a person's way to a screen: the dock or the side list is not there on a phone, so the page's own open() */
const show=async(p,id)=>{ await p.evaluate(()=>document.querySelectorAll('.win [aria-label="Close"],.win [aria-label="إغلاق"]').forEach(x=>x.click())); await p.waitForTimeout(350);
 await p.evaluate(id=>AURORA_OPEN(id),id); await p.waitForTimeout(900); };

async function screen(p,view,name,sel){ await p.waitForTimeout(400); const r=await scan(p,sel);
 ok(view+' '+name+': on screen with words', r.roots>0&&r.seen>0, r.roots+' boxes, '+r.seen+' text runs');
 ok(view+' '+name+': no untranslated string', !r.left.length, r.left.join(' | '));
 ok(view+' '+name+': nothing overflows', !r.over.length, r.over.join(' | '));
 ok(view+' '+name+': right to left', await p.evaluate(()=>document.documentElement.dir==='rtl'&&document.documentElement.lang==='ar'));
 if(SHOTS) await p.screenshot({path:SHOTS+'/'+view+'_'+name+'.png'}); }

(async()=>{
 const b=await chromium.launch({args:['--no-proxy-server']});
 for(const view of Object.keys(VIEWS)){
  if(!T){ const c=await b.newContext({viewport:VIEWS[view]}), s=await c.newPage(); await s.goto(B+'/'); await s.click('[data-langswitch]'); await screen(s,view,'signin','body');
    await s.fill('[name=username]','lena'); await s.fill('[name=password]','wrong'); await s.click('button[type=submit]'); await s.waitForTimeout(1500); await screen(s,view,'signin refused','body'); await c.close(); }
  const p=await person(b,view,'lena','ar');
  await screen(p,view,'gate','#gate'); await gateIn(p);
  await screen(p,view,'bar, dock, and chat strip','#bar,#dock,#cbar .cb-status');
  /* Ask: a person types in the Ask window (in English on the wide view, which makes the job) */
  await show(p,'ask'); if(view==='wide'){ await p.fill('#askIn',REQ); await p.press('#askIn','Enter'); await p.waitForTimeout(3500); await show(p,'ask'); }
  await screen(p,view,'ask','.win[data-id="ask"]');
  for(const id of ['work','decide','ledger']){ await show(p,id); await screen(p,view,id,'.win[data-id="'+id+'"]'); }
  await screen(p,view,'chat strip with a hold waiting','#cbar .cb-status');
  /* the positive control: the asker is offered the approve button */
  await show(p,'decide'); ok(view+' decide: the asker sees one approve control', await p.locator('.win [data-slice-ok]').count()===1);
  /* data marked as a person's words is only words the service sent */
  const bad=await p.evaluate(async()=>{ const s=await (await fetch('/board')).text(); return [...document.querySelectorAll('[data-user]')].map(e=>e.textContent).filter(t=>t&&!s.includes(JSON.stringify(t).slice(1,-1))); });
  ok(view+' marked user words all come from the service', !bad.length, bad.join(' | '));
  ok(view+' no page errors, no outside request', !p.errs.length&&!p.outside.length, p.errs.concat(p.outside).join(' | '));
  if(view==='wide'){ ok('Arabic face is fetched from the stack', p.fonts.some(f=>f.startsWith('200')), p.fonts.join(' '));
    const face=await p.evaluate(async()=>{ const l=await document.fonts.load('500 14px Inter','ابحث'), h=await document.fonts.load('600 14px Inter','ابحث'); return [l.map(f=>f.unicodeRange+' '+f.status),h.map(f=>f.unicodeRange+' '+f.status)]; });
    ok('Inter 500 and 600 draw Arabic from a served face', face.every(x=>x.some(s=>/U\+600/i.test(s)&&s.endsWith('loaded'))), JSON.stringify(face).slice(0,200));
    if(!process.env.QUICK){ await show(p,'work'); await p.evaluate(()=>document.querySelector('#dock [data-dock="aurora"]').click()); await p.waitForTimeout(900);
    console.log('COUNT  chat bar English strings (mockup sample chat): '+(await scan(p,'#cbar')).left.length);
    /* every app window: the switch reaches it (direction), and how much is still English is counted, not claimed */
    const all=await p.evaluate(()=>AURORA_APPS()); let rtl=0, clean=0, words=0;
    for(const id of all){ await show(p,id); const r=await scan(p,'.win[data-id="'+id+'"] .wc'); if(await p.evaluate(()=>document.documentElement.dir==='rtl')) rtl++; if(r.roots&&!r.left.length) clean++; words+=r.left.length; }
    console.log('COUNT  apps '+all.length+', right to left '+rtl+', fully Arabic '+clean+', English strings left '+words);
    ok('the switch reaches every app window', rtl===all.length, rtl+' of '+all.length); }
    /* back to English restores the exact words */
    await show(p,'decide'); await p.click('[data-langswitch]'); await p.waitForTimeout(600);
    const t=await p.evaluate(()=>[document.documentElement.dir,document.querySelector('.win[data-id="decide"]')?.textContent||'']);
    ok('switching back gives English, left to right', t[0]==='ltr'&&t[1].includes('Approve')&&t[1].includes('Waiting on you')&&!/[\u0600-\u06FF]/.test(t[1]), t[1].slice(0,120));
    await p.click('[data-langswitch]'); await p.reload(); await p.waitForTimeout(1500); ok('the choice is kept after a reload', await p.evaluate(()=>document.documentElement.dir)==='rtl'); }
  await p.context().close();
  for(const who of [process.env.MO||'mo','vic']){ const m=await person(b,view,who,'ar'); await gateIn(m); await show(m,'decide'); await m.waitForTimeout(3000);
   const got=await m.evaluate(async()=>{ const b=await (await fetch('/board')).json();
     return {holds:b.decide.length, flags:b.decide.map(d=>d.may_approve), buttons:[...document.querySelectorAll('[data-slice-ok],[data-approve]')].filter(e=>e.checkVisibility()).length, inDom:document.querySelectorAll('[data-slice-ok],[data-approve]').length,
      words:[...document.querySelectorAll('button')].filter(e=>e.checkVisibility()&&/^(Approve|موافقة)$/.test(e.textContent.trim())).map(e=>e.closest('[id],.win')?.id||e.className)}; });
   ok(view+' '+who+': the hold is listed and Decide shows no approve control', got.holds===1&&!got.buttons&&!got.inDom&&!got.words.length, JSON.stringify(got));
   await screen(m,view,'decide as '+who,'.win[data-id="decide"]');
   const r=await m.evaluate(async()=>{ const b=await (await fetch('/board')).json(); const r=await fetch('/decide',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:b.decide[0].id,decision:'approve'})}); return r.status; });
   ok(view+' '+who+': the door refuses the approve as well', r===409||r===403, r);
   await m.context().close(); }
 }
 /* the windows the other two changes added: nothing may overflow in either language; English strings are counted */
 for(const view of Object.keys(VIEWS)) for(const lang of ['ar','en']){
  const p=await person(b,view,T?'ada':'omar',lang); await gateIn(p); let left=0;
  for(const id of ['ask','work','decide','ledger','settings','people','groups','agents','meetings']){ await show(p,id); await p.waitForTimeout(1500);
   const r=await scan(p,'.win[data-id="'+id+'"]'); left+=lang==='ar'?r.left.length:0;
   ok(view+' '+lang+' omar '+id+': shown, nothing overflows', r.roots>0&&r.seen>0&&!r.over.length, r.over.join(' | '));
   if(SHOTS) await p.screenshot({path:SHOTS+'/'+view+'_'+lang+'_omar_'+id+'.png'}); }
  if(lang==='ar') console.log('COUNT  '+view+' omar, 9 windows: strings still in Latin letters (names, data, and untranslated words) '+left);
  ok(view+' '+lang+' omar: no page errors, no outside request', !p.errs.length&&!p.outside.length, p.errs.concat(p.outside).slice(0,3).join(' | '));
  await p.context().close(); }
 await b.close(); console.log(fails+' failed'); process.exit(fails?1:0);
})().catch(e=>{ console.log('FAIL  check stopped: '+e); process.exit(1); });
