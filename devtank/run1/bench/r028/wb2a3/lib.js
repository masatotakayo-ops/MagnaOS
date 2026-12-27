/* shared by collect.js and check.js: which surfaces, how to open them, how to walk them, how to read every string. */
const EXT='#tkCard,#tkPill,#tkChips,#tkGlow,#toasts,[class*="toast"],.pop,.menu,.xwmenu,.wt-pop,.wt-m,.wt-modal,[role="dialog"],[role="menu"]';
const SURF={
 wall:{win:'.win[data-id="wall"]', sel:'.win[data-id="wall"] .wc', open:p=>p.evaluate(()=>AURORA_OPEN('wall'))},
 stage:{win:'.win[data-id="stage"]', sel:'.win[data-id="stage"] .wc', open:p=>p.evaluate(()=>AURORA_OPEN('stage'))},
 flows:{win:'.win[data-id="flows"]', sel:'.win[data-id="flows"] .wc .au-main, .win[data-id="flows"] .wc:not(:has(.au-main))', open:p=>p.evaluate(()=>AURORA_OPEN('flows'))},
 evolve:{win:'.win[data-id="evolve"]', sel:'.win[data-id="evolve"] .wc .au-main, .win[data-id="evolve"] .wc:not(:has(.au-main))', open:p=>p.evaluate(()=>AURORA_OPEN('evolve'))},
 aurora:{win:'.win[data-id="settings"]', sel:'.win[data-id="settings"] .st-main', open:async p=>{ await p.evaluate(()=>AURORA_OPEN('settings')); await p.waitForTimeout(700);
   await p.evaluate(()=>{ const b=[...document.querySelectorAll('.win[data-id="settings"] .st-si')].find(x=>/^\s*(AURORA)/.test(x.textContent)); b&&b.click(); }); }},
 teach:{sel:'#tkCard,#tkPill,#tkChips,#tkGlow', open:async p=>{ await p.evaluate(()=>TEACH.start()); await p.waitForTimeout(Number(process.env.REC||20000));
   await p.evaluate(()=>TEACH.finish()); await p.waitForTimeout(5000); }},
};
/* every string under the surface and its pop-ups: text runs and the four spoken or shown attributes */
function scanIn(sel){
 const out=[], seen=new Set(), ATTR=['placeholder','aria-label','title','data-tip'];
 const roots=[...document.querySelectorAll(sel)];
 const one=(s,el,kind)=>{ const t=(s||'').replace(/\s+/g,' ').trim(); if(!t||!/[A-Za-z\u0600-\u06FF]/.test(t)) return; if(seen.has(kind+t)) return; seen.add(kind+t);
  out.push({t,kind,user:!!el.closest('[data-user]'),skip:!!el.closest('textarea,[contenteditable="true"],[data-langswitch]')&&kind==='text'}); };
 for(const r of roots){ const all=[r,...r.querySelectorAll('*')];
  for(const e of all){ if(e.closest('style,script,defs')) continue; for(const a of ATTR){ const v=e.getAttribute(a); if(v) one(v,e,a); }
   if((e.tagName==='INPUT'||e.tagName==='TEXTAREA')&&e.value&&!/^(checkbox|radio|range|password)$/.test(e.type)) one(e.value,e,'value');
   for(const n of e.childNodes) if(n.nodeType===3) one(n.nodeValue,e,'text'); } }
 return out;
}
const sleep=(p,ms)=>p.waitForTimeout(ms);
/* click every control inside the surface once; visit(state) is called after each click */
async function walk(p,name,visit,cap,budget){
 const s=SURF[name], done=new Set(), t0=Date.now(); let clicks=0;
 const root=s.sel+','+EXT;
 await s.open(p); await sleep(p,1200); await visit('open',root);
 while(clicks<cap&&Date.now()-t0<budget){
  const key=await p.evaluate(([sel,done])=>{ const els=[...document.querySelectorAll(sel)].flatMap(r=>[...r.querySelectorAll('button,[role="button"],[role="tab"],summary,[data-xwt],[data-wtopen]')]);
    for(const e of els){ if(!e.checkVisibility()||e.disabled) continue; if(e.closest('.au-side,.wb,[data-langswitch]')) continue;
     if(/^(Close|Minimi[sz]e|Maximi[sz]e)$/.test(e.getAttribute('aria-label')||'')&&e.closest('.wb')) continue;
     const k=(e.getAttribute('data-en-key')||'')+[...e.attributes].filter(a=>a.name.startsWith('data-')&&!/^data-(tip|en-key)$/.test(a.name)).map(a=>a.name+'='+a.value).join(';')+'|'+(e.__k||(e.__k=(e.getAttribute('data-k0')||e.className+' '+e.textContent.replace(/[\d\u0660-\u0669:%.]+/g,'').replace(/\s+/g,' ').trim().slice(0,40))));
     if(done.includes(k)) continue; e.setAttribute('data-walk','1'); return k; } return null; },[root,[...done]]);
  if(key==null) break; done.add(key); clicks++;
  await p.evaluate(()=>{ const e=document.querySelector('[data-walk]'); if(e){ e.removeAttribute('data-walk'); e.click(); } });
  await sleep(p,220); await visit('click '+clicks+' '+key.slice(0,60),root);
  if(!await p.evaluate(sel=>[...document.querySelectorAll(sel)].some(e=>e.checkVisibility()),s.sel)){ await s.open(p); await sleep(p,900); if(!await p.evaluate(sel=>!!document.querySelector(sel),s.sel)) continue; await visit('reopen',root); }
 }
 return {clicks,left:clicks>=cap||Date.now()-t0>=budget};
}
module.exports={SURF,EXT,scanIn,walk};
