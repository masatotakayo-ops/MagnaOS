// node replan_check.js <url> <token> <request> : drive the mockup to a failed check, then to Done.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/opt/node22/lib/node_modules/playwright');
(async()=>{
 const [url,token,TEXT]=process.argv.slice(2);
 const b=await chromium.launch(); const c=await b.newContext({viewport:{width:1440,height:900}});
 await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue({headers:{...r.request().headers(),Authorization:'Bearer '+token}}):r.abort());
 const p=await c.newPage(); const errors=[]; p.on('pageerror',e=>errors.push(String(e)));
 await p.goto(url+'/?noboot'); await p.waitForFunction(()=>window.SLICE); await p.click('#enter'); await p.waitForTimeout(2500);
 await p.evaluate(()=>{ window.SEEN=[]; AUR.on('*',e=>SEEN.push(e.type)); });
 const type=async t=>{ await p.keyboard.press('Control+k'); await p.fill('#cmdIn',t); await p.press('#cmdIn','Enter'); };
 const needed=n=>p.waitForFunction(n=>SEEN.filter(t=>t==='decision.needed').length>=n,n,{timeout:10000});
 const card=()=>p.evaluate(()=>{ const c=document.querySelector('.win[data-id="work"] [data-wo="J1"]'), col=c&&c.closest('[data-col]');
   return {column:col&&col.dataset.col, heading:col&&col.querySelector('.kch span').textContent}; });
 await type(TEXT); await needed(1); await type('approve'); await needed(2); await p.waitForTimeout(500);
 await type('approve'); await needed(3); await p.waitForTimeout(1500);
 const replan=await card();
 await p.locator('.win[data-id="work"]').getByText('Decide',{exact:true}).first().click(); await p.waitForTimeout(800);
 const item=p.locator('.win [data-slice]').filter({hasText:'Replan, the check failed'});
 replan.decide=await item.count()===1;
 await item.locator('[data-slice-ok]').click(); await needed(4);      // run the worker again, by the Decide card await p.waitForTimeout(500);
 await type('approve'); await p.waitForFunction(()=>SEEN.includes('verify.pass'),null,{timeout:10000}); await p.waitForTimeout(1500);
 console.log(JSON.stringify({replan,end:await card(),errors}));
 await b.close();
})().catch(e=>{ console.error(e); process.exit(1); });
