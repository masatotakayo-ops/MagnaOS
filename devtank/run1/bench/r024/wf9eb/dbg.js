const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--no-proxy-server']}); const pg=await b.newPage({viewport:{width:1280,height:800}});
 pg.on('console',m=>console.log('console',m.text().slice(0,200))); pg.on('pageerror',e=>console.log('err',String(e).slice(0,200)));
 await pg.goto('http://127.0.0.1:8765/'+(process.argv[2]||'')); 
 for(const t of [2,5,9]){ await pg.waitForTimeout(t*1000);
 console.log(await pg.evaluate(()=>({ready:!!window.__setupReady,wiz:!!window.WIZ,wz2:document.querySelectorAll('.wz2').length,step:(document.querySelector('.wz2-step')||{}).dataset?.step,enter:!!(document.getElementById('enter')&&document.getElementById('enter').offsetParent), next:[...document.querySelectorAll('.wz2 [data-wz2="next"]')].map(e=>[e.textContent,e.offsetParent!==null])})));}
 await pg.screenshot({path:'out/dbg.png'}); await b.close(); })();
