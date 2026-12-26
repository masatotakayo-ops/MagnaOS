// node browser_check.js <url> <token> <mode: real|naive> <request> : drives the mockup headless, prints what it saw.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/opt/node22/lib/node_modules/playwright');
(async()=>{
 const [url,token,mode,TEXT]=process.argv.slice(2);
 const auth={Authorization:'Bearer '+token};
 const b=await chromium.launch(); const c=await b.newContext({viewport:{width:1440,height:900}});
 // the token goes to this server only, never to anything else the page might load
 await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue({headers:{...r.request().headers(),...auth}}):r.abort());
 const p=await c.newPage(); const errors=[]; p.on('pageerror',e=>errors.push(String(e)));
 await p.goto(url+'/?noboot'+(mode==='naive'?'&bridge=naive':'')); await p.waitForFunction(()=>window.SLICE); await p.click('#enter'); await p.waitForTimeout(2500);
 await p.evaluate(()=>{ window.OBS={events:[],bell:0,glow:[],sweep:[]};
  const WANT=/^(job\.|worker\.|verify\.|decision\.|work\.started|policy\.|budget\.)/;
  AUR.on('*',e=>{ if(WANT.test(e.type)) OBS.events.push({type:e.type,data:e.data}); });
  new MutationObserver(ms=>ms.forEach(m=>m.addedNodes.forEach(n=>{ if(!n.classList) return;
    const w=n.closest('.win'), seen={win:w&&w.dataset.id,hasJob:!!(w&&w.querySelector('[data-wo="J1"]'))};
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
 if(mode==='naive') await p.evaluate(()=>SLICE.approve(OBS.events.filter(e=>e.type==='decision.needed')[1].data.id));
 else { await p.locator('.win[data-id="work"]').getByText('Decide',{exact:true}).first().click(); await p.waitForTimeout(800);
   await p.click('[data-slice-ok="'+before.open[0]+'"]'); }   // the send, by the Decide card
 if(mode==='replan'){ await p.waitForFunction(()=>OBS.events.some(e=>e.type==='verify.fail'),null,{timeout:10000}); await p.waitForTimeout(1500);
   const page=await p.evaluate(()=>document.body.innerText.replace(/\s+/g,' '));
   const s=await state(); console.log(JSON.stringify({mode,job:s.job,shown:page.includes('Replan'),done:(await p.evaluate(()=>OBS.events.some(e=>e.type==='verify.pass'))),errors})); return b.close(); }
 await p.waitForFunction(()=>OBS.events.some(e=>e.type==='verify.pass'),null,{timeout:10000});
 await p.waitForTimeout(2000);
 const after=await state(), obs=await p.evaluate(()=>OBS);
 const ended=await p.evaluate(()=>{ const c=document.querySelector('.win[data-id="work"] [data-wo="J1"]'); return c&&{column:(c.closest('[data-col]')||{dataset:{}}).dataset.col||null,text:c.innerText.replace(/\s+/g,' ')}; });
 console.log(JSON.stringify({mode,held,ended,obs,sentBefore:before.sent,sentAfter:after.sent,job:after.job,chainOk:after.chain_ok,
   ledger:after.events.map(e=>({type:e.type,data:e.data})),errors}));
 await b.close();
})().catch(e=>{ console.error(e); process.exit(1); });
