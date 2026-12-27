const {chromium}=require('playwright'); const fs=require('fs');
(async()=>{ const b=await chromium.launch(); const c=await b.newContext({viewport:{width:1280,height:800},extraHTTPHeaders:{Authorization:'Bearer '+JSON.parse(process.env.TOKS).lena}});
 const p=await c.newPage(); await p.goto(process.env.BASE+'/'); await p.waitForTimeout(1500);
 if(await p.locator('#gate').isVisible()){ await p.locator('#gate .btn').first().click(); await p.waitForTimeout(2000); }
 for(const id of process.argv[2].split(',')){
  await p.evaluate(()=>document.querySelectorAll('.win [aria-label="Close"]').forEach(x=>x.click())); await p.waitForTimeout(300);
  if(id==='search'){ await p.click('#openCmd'); } else await p.evaluate(id=>AURORA_OPEN(id),id);
  await p.waitForTimeout(1500);
  const r=await p.evaluate(id=>{ const root=id==='search'?document.querySelector('#cmd'):document.querySelector('.win[data-id="'+id+'"]')||[...document.querySelectorAll('.win')].pop(); if(!root) return null; const out=[];
    for(const e of [root,...root.querySelectorAll('*')]){ if(e.closest('script,style,svg')||!e.getClientRects().length) continue; for(const n of e.childNodes) if(n.nodeType===3&&/[A-Za-z]/.test(n.nodeValue)) out.push(n.nodeValue.trim()); for(const a of ['placeholder','aria-label','title','data-tip']) if(e.hasAttribute(a)) out.push('@'+e.getAttribute(a)); }
    return {win:root.dataset.id||root.id,out}; },id);
  console.log('=== '+id+' -> '+(r&&r.win)+' '+(r&&r.out.length)+' strings, '+(r&&new Set(r.out).size)+' unique'); if(r) console.log([...new Set(r.out)].join(' | ').slice(0,+process.argv[3]||500));
 }
 await b.close(); })();
