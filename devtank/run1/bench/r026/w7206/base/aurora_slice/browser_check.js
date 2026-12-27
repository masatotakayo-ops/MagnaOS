// node browser_check.js <url> <token> <mode: real|naive> <request> [theme name] [sky: day|night] : drives the mockup headless, prints what it saw.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/opt/node22/lib/node_modules/playwright');
(async()=>{
 const [url,token,mode,TEXT,THEME,SKY]=process.argv.slice(2);
 const auth={Authorization:'Bearer '+token};
 const b=await chromium.launch(); const c=await b.newContext({viewport:{width:1440,height:900}});
 // the token goes to this server only, never to anything else the page might load
 await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue({headers:{...r.request().headers(),...auth}}):r.abort());
 const p=await c.newPage(); const errors=[]; p.on('pageerror',e=>errors.push(String(e)));
 await p.goto(url+'/?noboot'+(mode==='naive'?'&bridge=naive':'')); await p.waitForFunction(()=>window.SLICE); await p.click('#enter'); await p.waitForTimeout(2500);
 // theme and sky are picked in the mockup's own command bar, so its own handlers restyle the page
 let look=null; const readability={};
 if(THEME){ for(const cmd of ['Theme: '+THEME,'Sky: '+SKY[0].toUpperCase()+SKY.slice(1)]){ await p.keyboard.press('Control+k'); await p.fill('#cmdIn',cmd); await p.press('#cmdIn','Enter'); await p.waitForTimeout(1500); }
   look=await p.evaluate(()=>({theme:localStorage.getItem('magnaos.theme'),classes:['dark','signature','sigpaper'].filter(c=>document.body.classList.contains(c))})); }
 // contrast of what is on screen: background = median luminance of the element's pixels, ink = the pixels furthest from it
 const contrast=async loc=>{ const png=(await loc.screenshot()).toString('base64'); return p.evaluate(async d=>{ const i=new Image(); i.src='data:image/png;base64,'+d; await i.decode();
   const c=document.createElement('canvas'); c.width=i.width; c.height=i.height; const x=c.getContext('2d'); x.drawImage(i,0,0); const px=x.getImageData(0,0,c.width,c.height).data;
   const lin=v=>{ v/=255; return v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4); }, L=[]; for(let k=0;k<px.length;k+=4) L.push(.2126*lin(px[k])+.7152*lin(px[k+1])+.0722*lin(px[k+2]));
   L.sort((a,b)=>a-b); const bg=L[L.length>>1], R=L.map(l=>(Math.max(l,bg)+.05)/(Math.min(l,bg)+.05)).sort((a,b)=>a-b); return Math.round(R[Math.floor(R.length*.98)]*100)/100; },png); };
 await p.evaluate(()=>{ window.OBS={events:[],bell:0,glow:[],sweep:[],world:[],flat:[],warnBanner:[],warnCard:0};
   new MutationObserver(()=>{ for(const t of document.querySelectorAll('#toasts .toast')) for(const m of t.textContent.matchAll(/Budget at \d+ percent/g)) if(!OBS.warnBanner.includes(m[0])) OBS.warnBanner.push(m[0]); }).observe(document.body,{childList:true,subtree:true});
  const WANT=/^(job\.|worker\.|verify\.|decision\.|work\.started|policy\.|budget\.)/;
  AUR.on('*',e=>{ if(WANT.test(e.type)) OBS.events.push({type:e.type,data:e.data}); });
  new MutationObserver(ms=>ms.forEach(m=>m.addedNodes.forEach(n=>{ if(!n.classList) return;
    const w=n.closest('.win'), seen={win:w&&w.dataset.id,hasJob:!!(w&&w.querySelector('[data-wo="J1"]'))};
    for(const k of ['warm','hm','pk']) if(n.classList.contains('chor-'+k)) OBS.world.push(k);
    if(/chor-(ring|wedge|sweep)/.test(n.className)){ const s=getComputedStyle(n), r=n.getBoundingClientRect();   // an effect that paints nothing is no reaction
      if(!r.width||!r.height||!n.getAnimations().length||s.display==='none'||s.visibility==='hidden'||(s.boxShadow==='none'&&s.backgroundImage==='none')) OBS.flat.push(n.className); }
    if(n.classList.contains('chor-ring')&&n.closest('#bellB')) OBS.bell++;
    if(n.classList.contains('chor-wedge')) OBS.glow.push(Object.assign(seen,{color:n.style.getPropertyValue('--wc')}));
    if(n.classList.contains('chor-sweep')) OBS.sweep.push(Object.assign(seen,{bar:n.classList.contains('bar')}));
  }))).observe(document.body,{childList:true,subtree:true}); });
 const type=async t=>{ await p.keyboard.press('Control+k'); await p.fill('#cmdIn',t); await p.press('#cmdIn','Enter'); };
 const state=async()=>(await fetch(url+'/state',{headers:auth})).json();
 const needed=n=>p.waitForFunction(n=>OBS.events.filter(e=>e.type==='decision.needed').length>=n,n,{timeout:10000});
 if(mode==='naive') await p.evaluate(t=>SLICE.ask(t),TEXT); else await type(TEXT);
 await needed(1); await p.waitForTimeout(800);
 if(mode==='naive') await p.evaluate(()=>SLICE.approve(OBS.events.find(e=>e.type==='decision.needed').data.id));
 else await type('approve the start');                       // the start, by a plain sentence
 await needed(2); await p.waitForTimeout(2500);
 const held={card:!!(await p.$('.win[data-id="work"] [data-wo="J1"]'))};
 const before=await state();
 if(mode==='reject'){ await p.locator('.win[data-id="work"]').getByText('Decide',{exact:true}).first().click(); await p.waitForTimeout(800);
   await p.click('[data-slice-no="'+before.open[0]+'"]'); await p.waitForFunction(()=>OBS.events.some(e=>e.type==='job.cancelled'),null,{timeout:10000});
   const s=await state(); console.log(JSON.stringify({mode,job:s.job,sent:s.sent,open:s.open,chainOk:s.chain_ok,errors})); return b.close(); }
 if(mode==='naive') await p.evaluate(()=>SLICE.approve(OBS.events.filter(e=>e.type==='decision.needed')[1].data.id));
 else { await p.locator('.win[data-id="work"]').getByText('Decide',{exact:true}).first().click(); await p.waitForTimeout(800);
   if(THEME){ const card=p.locator('[data-slice="'+before.open[0]+'"]'); await card.scrollIntoViewIfNeeded();
     for(const [k,sel] of [['title','b'],['body','p'],['approve','[data-slice-ok]']]) readability[k]=await contrast(card.locator(sel).first());
     if(process.env.AURORA_SHOTS) await p.screenshot({path:process.env.AURORA_SHOTS+'/'+(THEME+'-'+SKY).replace(/ /g,'_')+'.png'}); }
   await p.click('[data-slice-ok="'+before.open[0]+'"]'); }   // the send, by the Decide card
 if(mode==='replan'){ await p.waitForFunction(()=>OBS.events.some(e=>e.type==='verify.fail'),null,{timeout:10000}); await p.waitForTimeout(1500);
   const page=await p.evaluate(()=>document.body.innerText.replace(/\s+/g,' '));
   const s=await state(); console.log(JSON.stringify({mode,job:s.job,shown:page.includes('Replan'),done:(await p.evaluate(()=>OBS.events.some(e=>e.type==='verify.pass'))),errors})); return b.close(); }
 await p.waitForFunction(()=>OBS.events.some(e=>e.type==='verify.pass'),null,{timeout:10000});
 await p.waitForTimeout(2000);
 const after=await state();
 await p.evaluate(()=>{ open('decide'); }); await p.waitForTimeout(600);
 const obs=await p.evaluate(()=>Object.assign(OBS,{warnCard:document.querySelectorAll('[data-slice-warn]').length}));
 const ended=await p.evaluate(()=>{ const c=document.querySelector('.win[data-id="work"] [data-wo="J1"]'); return c&&{column:(c.closest('[data-col]')||{dataset:{}}).dataset.col||null,text:c.innerText.replace(/\s+/g,' ')}; });
 console.log(JSON.stringify({mode,look,readability,held,ended,obs,sentBefore:before.sent,sentAfter:after.sent,job:after.job,chainOk:after.chain_ok,
   ledger:after.events.map(e=>({type:e.type,data:e.data})),errors}));
 await b.close();
})().catch(e=>{ console.error(e); process.exit(1); });
