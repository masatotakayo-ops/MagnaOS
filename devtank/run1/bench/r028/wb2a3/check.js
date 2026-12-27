/* check.js <surface...>  env: BASE, TOKEN, VIEW=wide|narrow, OUT=dir. Arabic on; walk each surface, record
   every string it ever showed (sampled every 250 ms) and every overflow or overlap after each click. */
const {chromium}=require('playwright'); const fs=require('fs'); const L=require('./lib.js');
const VIEW=process.env.VIEW||'wide', SIZE={wide:{width:1280,height:800},narrow:{width:360,height:740}}[VIEW];
const KEEP=new Set(JSON.parse(fs.readFileSync(__dirname+'/keep.json')));
/* Latin that may stand inside an Arabic sentence: names of products, models, files, ids, units */
const NAMES=new RegExp(fs.readFileSync(__dirname+'/names.txt','utf8').trim().split('\n').join('|'),'g');
function layout(sel){
 const over=[], rects=[], roots=[...document.querySelectorAll(sel)].filter(e=>e.checkVisibility({opacityProperty:true,visibilityProperty:true})&&e.getClientRects().length);
 const who=e=>e.tagName.toLowerCase()+(typeof e.className==='string'&&e.className?'.'+e.className.trim().split(/\s+/)[0]:'')+' "'+(e.textContent||'').trim().slice(0,24)+'"';
 const shown=e=>e.checkVisibility({opacityProperty:true,visibilityProperty:true});
 for(const root of roots){ const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT); let n;
  while((n=w.nextNode())){ const e=n.parentElement; if(!n.nodeValue.trim()||e.closest('script,style,svg,.xwd,.xwstage-desk')||!shown(e)) continue;
   let h=e; while(h!==root&&getComputedStyle(h).display.startsWith('inline')) h=h.parentElement;
   /* cut: inside a box that scrolls or ends in an ellipsis by design */
   let cut=false, sx=false; for(let a=e;a&&a!==document.body;a=a.parentElement){ const cs=getComputedStyle(a); if(cs.textOverflow==='ellipsis') cut=true; if(/auto|scroll/.test(cs.overflowX)&&a.scrollWidth>a.clientWidth+1) sx=true; }
   if(cut||sx) continue;
   const g=document.createRange(); g.selectNodeContents(n); const box=h.getBoundingClientRect();
   let clip=null; for(let a=h;a&&a!==document.body;a=a.parentElement) if(/hidden|clip/.test(getComputedStyle(a).overflowX)){ clip=a.getBoundingClientRect(); break; }
   for(const r of g.getClientRects()){ if(r.width<=1||box.width<=1) continue;
    if(r.left<box.left-2||r.right>box.right+2) over.push('words leave box '+who(e));
    if(r.left<-1.5||r.right>innerWidth+1.5) over.push('off screen '+who(e));
    else if(clip&&(r.left<clip.left-2||r.right>clip.right+2)) over.push('clipped '+who(e));
    const x=r.left+r.width/2, y=r.top+r.height/2; const top=document.elementFromPoint(x,y);
    if(top&&(top===e||e.contains(top))) rects.push([r,e]); } } }
 for(let i=0;i<rects.length;i++) for(let j=i+1;j<rects.length;j++){ const [a,x]=rects[i], [b,y]=rects[j]; if(x===y) continue;
  const dx=Math.min(a.right,b.right)-Math.max(a.left,b.left), dy=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
  if(dx>2&&dy>4) over.push('overlap '+who(x)+' with '+who(y)); }
 for(const root of roots) for(const e of [root,...root.querySelectorAll('*')]){ if(e.closest('.xwd')||!shown(e)||!/auto|scroll/.test(getComputedStyle(e).overflowX)) continue;
  if(e.clientWidth>0&&e.scrollWidth>e.clientWidth+2) over.push('scrolls sideways by '+(e.scrollWidth-e.clientWidth)+' '+who(e)); }
 if(document.documentElement.scrollWidth>innerWidth+1) over.push('page scrolls sideways');
 return [...new Set(over)];
}
(async()=>{const b=await chromium.launch({args:['--no-proxy-server']}); const out=process.env.OUT||'out'; fs.mkdirSync(out,{recursive:true}); let bad=0;
for(const name of process.argv.slice(2)){
 const c=await b.newContext({viewport:SIZE,extraHTTPHeaders:process.env.PW?{}:{Authorization:'Bearer '+process.env.TOKEN}});
 if(!process.env.EN) await c.addInitScript(()=>localStorage.setItem('aurora.lang','ar'));
 const p=await c.newPage(); const errs=[]; p.on('pageerror',x=>errs.push(String(x).slice(0,160)));
 if(process.env.PW){ await p.goto(process.env.BASE+'/'); await p.fill('[name=username]',process.env.WHO||'lena'); await p.fill('[name=password]',process.env.PW); await Promise.all([p.waitForNavigation(),p.click('button[type=submit]')]); }
 else await p.goto(process.env.BASE+'/?noboot'); await p.waitForTimeout(1500);
 await p.evaluate(()=>{ const g=document.querySelector('#gate'); if(g&&g.checkVisibility()) g.querySelector('.btn').click(); }); await p.waitForTimeout(2500);
 await p.addScriptTag({content:`window.__seen=new Map(); window.__scan=${L.scanIn}; setInterval(()=>{ if(!window.__root) return; for(const x of __scan(__root)) if(!x.user&&!x.skip) __seen.set(x.t,x.kind); },250);`});
 const over={}; let states=0;
 const doWalk=name==='soak'?async(p,n,visit)=>{ const root=L.SURF.stage.sel+','+L.EXT; await L.SURF.stage.open(p); await p.waitForTimeout(1200); await visit('open',root);
   const ids=await p.evaluate(()=>WSTAGE.workers.map(w=>w.id)); let clicks=0;
   for(const id of ids){ await p.evaluate(id=>WSTAGE.focus(id),id); for(let k=0;k<6;k++){ await p.waitForTimeout(2500); await visit(id+' '+k,root);
       if(k===2) await p.evaluate(()=>WSTAGE.takeover()); if(k===3) await p.evaluate(()=>WSTAGE.handback()); if(k===4) await p.evaluate(()=>WSTAGE.approve()); clicks++; } }
   return {clicks}; }:L.walk;
 const whole=(L.SURF[name]||L.SURF.stage).win;
 const r=await doWalk(p,name,async(st,root)=>{ states++; if(whole) root=whole+','+root;
   await p.evaluate(root=>{ window.__root=root; for(const x of __scan(root)) if(!x.user&&!x.skip) __seen.set(x.t,x.kind); },root);
   for(const o of await p.evaluate(`(${layout})(${JSON.stringify(whole||L.SURF[name].sel)})`)) if(!over[o]) over[o]=st;
   if(st==='open') await p.screenshot({path:out+'/'+VIEW+'_'+name+'.png'}); },Number(process.env.CAP||200),Number(process.env.MS||100000));
 await p.screenshot({path:out+'/'+VIEW+'_'+name+'_end.png'});
 const all=await p.evaluate(()=>[...__seen.keys()]);
 /* switching back must leave no Arabic in the window */
 await p.evaluate(()=>{ window.__root=''; AURORA_LANG.set('en'); }); await p.waitForTimeout(400);
 const back=await p.evaluate(sel=>__scan(sel).filter(x=>!x.user&&/[\u0600-\u06FF]/.test(x.t)).map(x=>x.t+(x.t.includes("دون")?" @ "+[...document.querySelectorAll("*")].filter(e=>[...e.childNodes].some(n=>n.nodeType===3&&n.nodeValue.includes("دون جدول"))||[...e.attributes].some(a=>a.value.includes("دون جدول"))).map(e=>e.outerHTML.slice(0,300)).join(" ## "):"")),(whole?whole+',':'')+(L.SURF[name]||L.SURF.stage).sel+','+L.EXT);
 const left=all.filter(t=>!KEEP.has(t)&&/[A-Za-z]/.test(t.replace(NAMES,'')));
 const kept=all.filter(t=>KEEP.has(t));
 const arabic=all.filter(t=>/[\u0600-\u06FF]/.test(t)).length;
 const ok=!left.length&&!Object.keys(over).length&&!errs.length&&states>1&&arabic>0&&!back.length;
 if(!ok) bad++;
 console.log((ok?'PASS':'FAIL')+` ${VIEW} ${name}: ${states} states, ${arabic} Arabic strings, ${left.length} untranslated, ${Object.keys(over).length} layout faults, ${kept.length} identifiers kept${r.left?', walk capped':''}, ${back.length} Arabic left after switching back${errs.length?' ERR '+errs[0]:''}`);
 fs.writeFileSync(out+'/'+VIEW+'_'+name+'.json',JSON.stringify({left,over,kept,errs,back},null,1));
 await c.close(); }
await b.close(); process.exit(bad?1:0);})();
