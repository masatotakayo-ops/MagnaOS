const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--no-proxy-server']}); const p=await (await b.newContext({viewport:{width:+process.env.W||360,height:740}})).newPage(); await p.addInitScript(()=>localStorage.setItem('aurora.lang','ar'));
 await p.goto(process.env.BASE+'/'); await p.waitForTimeout(1500); if(await p.locator('#gate').isVisible()){ await p.locator('#gate .btn').first().click(); await p.waitForTimeout(2200); }
 await p.evaluate(()=>AURORA_OPEN('settings')); await p.waitForTimeout(1800);
 await p.evaluate(()=>document.querySelector('.win[data-id="settings"] .sy-tiles').scrollIntoView()); await p.waitForTimeout(400); await p.screenshot({path:'p_'+(process.env.W||360)+'.png'});
 console.log(await p.evaluate(()=>{ const w=document.querySelector('.win[data-id="settings"]'); const out=[]; const seen=new Set();
  const d=e=>{ if(!e) return; const c=getComputedStyle(e), r=e.getBoundingClientRect(); return e.tagName+'.'+String(e.className).replace(/ /g,'.')+' w='+Math.round(r.width)+' x='+Math.round(r.left)+' d='+c.display+' ws='+c.whiteSpace+' ov='+c.overflow+' grid='+c.gridTemplateColumns+' flex='+c.flexWrap; };
  for(const sel of ['.win[data-id="settings"]','.wc','.st-wrap','.st-main','.st-body','.st-sec','.st-grp','.st-leg','.sy-tiles','.sy-tile','.sy-tile .sy-tt','.sy-tile .sy-tt b','.sy-tile .sy-tt span','[data-aset]','[data-aset-row]','.st-row','.sd-ssrow','.st-wsc','.st-ov']) out.push(sel+' => '+d(sel[0]==='.'&&sel.startsWith('.win')?w:w.querySelector(sel)));
  return out.join('\n'); }));
 await b.close(); })();
