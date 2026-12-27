/* Toasts in Arabic: the service answers with bad bodies (put in by the browser) and each toast must be Arabic words, never JSON */
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--no-proxy-server']}); let fails=0;
 const c=await b.newContext({viewport:{width:360,height:740},extraHTTPHeaders:process.env.TOKS?{Authorization:'Bearer '+JSON.parse(process.env.TOKS).lena}:{}}); const p=await c.newPage();
 await p.addInitScript(()=>localStorage.setItem('aurora.lang','ar')); await p.goto(process.env.BASE+'/'); if(!process.env.TOKS){ await p.fill('[name=username]','lena'); await p.fill('[name=password]',process.env.PW); await Promise.all([p.waitForNavigation(),p.click('button[type=submit]')]); } await p.waitForTimeout(1500); await p.locator('#gate .btn').first().click(); await p.waitForTimeout(2200);
 for(const [name,status,body] of [['object as reason',409,'{"error":{"code":7,"why":"x"}}'],['no reason',409,'{}'],['JSON text as reason',409,'{"error":"{\\"code\\":7}"}'],['HTML, not JSON',500,'<html>boom</html>'],['array as reason',403,'{"error":["a","b"]}']]){
  await p.evaluate(()=>document.querySelectorAll('.toast').forEach(t=>t.remove()));
  await p.route('**/ask',r=>r.fulfill({status,contentType:'application/json',body})); await p.evaluate(()=>SLICE.ask('hello there')); await p.waitForTimeout(900); await p.unroute('**/ask');
  const t=await p.evaluate(()=>[...document.querySelectorAll('.toast .tx')].map(e=>e.textContent.trim()));
  const ok=t.length>0&&t.every(x=>/[\u0600-\u06FF]/.test(x)&&!/[{}\[\]<>"]|undefined|null|object|[A-Za-z]{2,}/.test(x.replace(/AURORA/g,''))); if(!ok) fails++; console.log((ok?'PASS':'FAIL')+'  '+name+'  '+JSON.stringify(t)); }
 await b.close(); console.log(fails+' failed'); })();
