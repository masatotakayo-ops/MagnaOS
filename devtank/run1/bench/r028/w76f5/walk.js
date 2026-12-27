/* Every served app window, English and Arabic, 1280x800 and 360x740: overflow, broken words, overlapping text.
   env BASE, and TOKS (single test server) or PW+WHO (stack). argv: out.json [ids,comma] [views] [langs] */
const {chromium}=require('playwright'); const fs=require('fs');
const B=process.env.BASE, T=process.env.TOKS&&JSON.parse(process.env.TOKS), WHO=process.env.WHO||'lena';
const [OUT,IDS,VIEWS='wide,narrow',LANGS='en,ar']=process.argv.slice(2);
const SIZE={wide:{width:1280,height:800},narrow:{width:360,height:740},tiny:{width:320,height:640}};
const scan=(p,id)=>p.evaluate(id=>{ const root=document.querySelector('.win[data-id="'+id+'"]'); if(!root) return {missing:1,bad:[],latin:0};
  const shown=e=>e.checkVisibility({opacityProperty:true,visibilityProperty:true});
  const rootBox=root.getBoundingClientRect(), bad={}, rows=[]; let latin=0;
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
        if(out>2&&!sx&&!ell) add('outside',word+' +'+Math.round(out)+' in '+path);
        const x0=Math.max(r.left,L),x1=Math.min(r.right,R),y0=Math.max(r.top,Tp),y1=Math.min(r.bottom,Bt); if(x1-x0>1&&y1-y0>1) rows.push({x0,x1,y0,y1,e,word,path}); } } }
  /* two words drawn on each other: both on top at the shared point, more than a touch */
  rows.sort((a,b)=>a.y0-b.y0);
  for(let i=0;i<rows.length;i++) for(let j=i+1;j<rows.length&&rows[j].y0<rows[i].y1;j++){ const a=rows[i],b=rows[j]; if(a.e===b.e) continue;
    const x=Math.min(a.x1,b.x1)-Math.max(a.x0,b.x0), y=Math.min(a.y1,b.y1)-Math.max(a.y0,b.y0);
    if(x<=3||y<=Math.min(a.y1-a.y0,b.y1-b.y0)*.4) continue;
    const t=document.elementFromPoint(Math.max(a.x0,b.x0)+x/2,Math.max(a.y0,b.y0)+y/2); if(!t||!(t===a.e||t===b.e||a.e.contains(t)||b.e.contains(t))) continue;
    add('overlap',a.word+' x '+b.word+' in '+a.path+' and '+b.path); }
  if(rootBox.left<-1.5||rootBox.right>innerWidth+1.5) add('offscreen','window '+Math.round(rootBox.left)+'..'+Math.round(rootBox.right));
  if(document.documentElement.scrollWidth>innerWidth+1) add('offscreen','page scrolls '+document.documentElement.scrollWidth);
  for(const k in bad) bad[k]=[...new Set(bad[k])];
  return {bad,latin,words:rows.length}; },id);
(async()=>{ const b=await chromium.launch({args:['--no-proxy-server']}); const res={}; let errs=[];
 for(const view of VIEWS.split(',')) for(const lang of LANGS.split(',')){
  const c=await b.newContext({viewport:SIZE[view],reducedMotion:'reduce',extraHTTPHeaders:T?{Authorization:'Bearer '+T[WHO]}:{}}); const p=await c.newPage();
  p.on('pageerror',e=>errs.push(String(e).slice(0,160)));
  await p.addInitScript(l=>{ try{ localStorage.setItem('aurora.lang',l); }catch(e){} },lang);
  await p.goto(B+'/'); if(!T){ await p.fill('[name=username]',WHO); await p.fill('[name=password]',process.env.PW); await Promise.all([p.waitForNavigation(),p.click('button[type=submit]')]); }
  await p.waitForTimeout(1500);
  if(await p.locator('#gate').isVisible()){ await p.locator('#gate .btn').first().click(); await p.waitForTimeout(2200); }
  const all=IDS&&IDS!=='all'?IDS.split(','):await p.evaluate(()=>AURORA_APPS());
  for(const id of all){ await p.evaluate(()=>document.querySelectorAll('.win [aria-label="Close"],.win [aria-label="إغلاق"]').forEach(x=>x.click())); await p.waitForTimeout(250);
    await p.evaluate(id=>AURORA_OPEN(id),id); await p.waitForTimeout(700); res[view+' '+lang+' '+id]=await scan(p,id); if(process.env.SHOTS) await p.screenshot({path:process.env.SHOTS+'/'+view+'_'+lang+'_'+id+'.png'}); }
  await c.close(); }
 await b.close(); fs.writeFileSync(OUT,JSON.stringify({res,errs},null,1));
 const tot={}; for(const [k,v] of Object.entries(res)){ const [vw,l]=k.split(' '), t=tot[vw+' '+l]||(tot[vw+' '+l]={windows:0,clean:0,missing:0,broken:0,outside:0,overlap:0,offscreen:0,latin:0});
   t.windows++; t.latin+=v.latin; if(v.missing) t.missing++; let n=0; for(const [kk,a] of Object.entries(v.bad)){ t[kk]+=a.length; n+=a.length; } if(!n&&!v.missing) t.clean++; }
 console.log(JSON.stringify(tot)); console.log('page errors',errs.length,errs.slice(0,3)); })();
