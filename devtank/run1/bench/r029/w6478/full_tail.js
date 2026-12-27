const nameRe=new RegExp('(?<![A-Za-z])('+NAMES.map(n=>n.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|')+')(?![A-Za-z])','g');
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
    const ids=process.env.ONLY?process.env.ONLY.split(','):await p.evaluate(()=>window.AURORA_APPS());
    for(const id of ids){ await close(); await p.evaluate(id=>window.AURORA_OPEN(id),id); await p.waitForTimeout(/admincenter|settings|people|groups|agents|meetings|huddles|inbox|calendar|files|convos|projects|vscode/.test(id)?1500:500);
      const W=await p.evaluate(id=>document.querySelector('.win[data-id="'+id+'"]')?id:[...document.querySelectorAll('.win')].pop()?.dataset.id,id); if(!W){ ok(view+' window '+id+' opens',false); continue; }
      const root='.win[data-id="'+W+'"]'; await take(id,root,W); all[id]=1;
      /* the pages inside: Settings categories, Admin sections, and the side list of the workspace window (once) */
      const inner={settings:'.st-si',admincenter:'.adc-ni',work:'.au-it'}[id];
      if(inner){ const n=await p.locator(root+' '+inner).count(); for(let i=0;i<n;i++){ const moved=await p.evaluate(([s,i])=>{ const e=document.querySelectorAll(s)[i]; if(!e) return 0; e.click(); return 1; },[root+' '+inner,i]); if(!moved) continue; await p.waitForTimeout(700);
          const now=await p.evaluate(()=>[...document.querySelectorAll('.win')].pop()?.dataset.id); if(now) await take(id+' page '+i,'.win[data-id="'+now+'"]',now); } } }
    await close();
    for(const [name,sel,root] of [['bell','#bellB','#bellP'],['search','#openCmd','#cmd,#en-srch'],['desktop menu','#wkB','body'],['widgets','#addW','body'],['clock','#clock','body']]){ if(!await p.locator(sel).isVisible()) continue; await p.locator(sel).click({timeout:4000}).catch(()=>{}); await p.waitForTimeout(800); await take('panel '+name,'body'); await p.keyboard.press('Escape'); await p.waitForTimeout(400); await close(); }
    await p.keyboard.press('Control+k'); await p.waitForTimeout(600); await take('command bar','body'); await p.keyboard.press('Escape'); await p.waitForTimeout(400);
    if(await p.locator('#modeB').isVisible()){ await p.click('#modeB'); await p.waitForTimeout(2000); await take('simple mode','body','_desk'); await p.click('#modeB').catch(()=>{}); await p.waitForTimeout(1200); await close(); }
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
