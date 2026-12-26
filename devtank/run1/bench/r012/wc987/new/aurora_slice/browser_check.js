// node browser_check.js <url> <mode: real|naive> : drives the mockup headless and prints what it saw as JSON.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/opt/node22/lib/node_modules/playwright');
const TEXT='Chase the delayed solder paste shipment for Line 3 with the supplier';
(async()=>{
 const [url,mode]=process.argv.slice(2);
 const auth={Authorization:'Bearer '+process.env.AURORA_TOKEN};   // stands in for the shell that signs the person in
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1440,height:900},extraHTTPHeaders:auth}); const errors=[];
 p.on('pageerror',e=>errors.push(String(e)));
 await p.goto(url+'/?noboot'+(mode==='real'?'':'&bridge='+mode)); await p.waitForFunction(()=>window.SLICE); await p.click('#enter'); await p.waitForTimeout(2500);   // sign in on the mockup's own login screen
 await p.evaluate(()=>{ window.OBS={events:[],bell:0,glow:[],sweep:[]};
  const WANT=/^(job\.|worker\.|verify\.|decision\.|work\.started|policy\.|budget\.)/;
  AUR.on('*',e=>{ if(WANT.test(e.type)) OBS.events.push({type:e.type,data:e.data}); });
  new MutationObserver(ms=>ms.forEach(m=>m.addedNodes.forEach(n=>{ if(!n.classList) return;
    const w=n.closest('.win'), seen={win:w&&w.dataset.id,hasJob:!!(w&&w.querySelector('[data-wo="WO-S1"]'))};
    if(n.classList.contains('chor-ring')&&n.closest('#bellB')) OBS.bell++;
    if(n.classList.contains('chor-wedge')) OBS.glow.push(Object.assign(seen,{color:n.style.getPropertyValue('--wc'),animations:n.getAnimations().length}));
    if(n.classList.contains('chor-sweep')) OBS.sweep.push(Object.assign(seen,{bar:n.classList.contains('bar')}));
  }))).observe(document.body,{childList:true,subtree:true}); });
 const count=()=>p.evaluate(()=>+document.querySelector('#bellN').textContent||0);
 const badgeBefore=await count();
 if(mode==='naive') await p.evaluate(t=>SLICE.ask(t),TEXT);
 else { await p.keyboard.press('Control+k'); await p.fill('#cmdIn',TEXT); await p.press('#cmdIn','Enter'); }
 await p.waitForFunction(()=>OBS.events.some(e=>e.type==='decision.needed'),null,{timeout:10000});
 await p.waitForTimeout(2500);   // longer than the 500 ms pending watcher and the 1.45 s glow
 const held=await p.evaluate(()=>({card:!!document.querySelector('.win[data-id="work"] .kd.held[data-wo="WO-S1"], .win[data-id="work"] [data-wo="WO-S1"].held'),
   windows:[...document.querySelectorAll('#wins .win')].map(w=>w.dataset.id),
      eventsSoFar:OBS.events.map(e=>e.type)}));
 held.badgeAdded=await count()-badgeBefore;
 if(mode==='real'){ await p.locator('.win[data-id="work"]').getByText('Decide',{exact:true}).first().click();   // the window's own left menu
   await p.waitForTimeout(800); }
 held.approve=mode!=='naive'&&await p.locator('[data-slice-ok]').isVisible();
 const before=await (await fetch(url+'/state',{headers:auth})).json();
 if(mode==='naive') await p.evaluate(()=>SLICE.approve(OBS.events.find(e=>e.type==='decision.needed').data.id));
 else await p.click('[data-slice-ok]');
 await p.waitForFunction(()=>OBS.events.some(e=>e.type==='worker.done'),null,{timeout:10000});
 await p.waitForTimeout(2000);
 const after=await (await fetch(url+'/state',{headers:auth})).json();
 const obs=await p.evaluate(()=>OBS);
 const ended=await p.evaluate(()=>{ const c=document.querySelector('.win[data-id="work"] [data-wo="WO-S1"]'); return c&&{column:(c.closest('[data-col]')||{dataset:{}}).dataset.col||null,text:c.innerText.replace(/\s+/g,' ')}; });
 console.log(JSON.stringify({mode,held,ended,obs,sentBefore:before.sent,sentAfter:after.sent,job:after.job,chainOk:after.chain_ok,
   ledger:after.events.map(e=>({type:e.type,data:e.data})),mocked:after.mocked,errors}));
 await b.close();
})().catch(e=>{ console.error(e); process.exit(1); });
