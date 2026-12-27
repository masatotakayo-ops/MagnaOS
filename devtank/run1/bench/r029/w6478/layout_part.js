const scan=(p,id)=>p.evaluate(id=>{ const root=id==='_desk'?document.body:(document.querySelector('.win[data-id="'+id+'"]')||[...document.querySelectorAll('.win')].pop()); if(!root) return {missing:1,bad:[],latin:0};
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
  for(;at<14;at++){ const moved=await p.evaluate(({id,at})=>{ const root=id==='_desk'?document.body:(document.querySelector('.win[data-id="'+id+'"]')||[...document.querySelectorAll('.win')].pop()); let m=0;
      for(const e of [root,...root.querySelectorAll('*')]) if(e.scrollHeight>e.clientHeight+4&&/auto|scroll/.test(getComputedStyle(e).overflowY)){ const to=Math.min(at*Math.floor(e.clientHeight*.8),e.scrollHeight-e.clientHeight); if(to>e.scrollTop+1){ e.scrollTop=to; m++; } }
      return m; },{id,at}); if(!moved) break; await p.waitForTimeout(60); const s=await scan(p,id); out.screens++; out.latin=Math.max(out.latin,s.latin); out.cut+=s.cut||0;
    for(const k in s.bad) out.bad[k]=[...new Set((out.bad[k]||[]).concat(s.bad[k]))]; }
  return out; };
