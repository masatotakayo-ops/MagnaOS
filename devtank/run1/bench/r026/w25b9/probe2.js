const {chromium}=require('playwright'); const B=process.env.BASE, T=JSON.parse(process.env.TOKS);
(async()=>{ const b=await chromium.launch({args:['--no-proxy-server']});
 const c=await b.newContext({viewport:{width:360,height:740},extraHTTPHeaders:{Authorization:'Bearer '+T.lena}}), p=await c.newPage();
 await p.goto(B+'/'); await p.waitForTimeout(1200); await p.locator('[data-langswitch]').first().evaluate(e=>{ if(window.AURORA_LANG.get()!=='ar') e.click(); });
 await p.locator('#gate .btn').first().click(); await p.waitForTimeout(2200); await p.evaluate(()=>AURORA_OPEN('ask')); await p.waitForTimeout(1500);
 console.log(await p.evaluate(()=>{ const e=document.querySelector('.win .pj-arh'); const g=document.createRange(); g.selectNodeContents(e); const cs=getComputedStyle(e); const R=x=>[Math.round(x.left),Math.round(x.right),Math.round(x.width),Math.round(x.top)];
  return JSON.stringify({box:R(e.getBoundingClientRect()),rects:[...g.getClientRects()].map(R),ws:cs.whiteSpace,w:cs.width,d:cs.direction,disp:cs.display,fs:cs.fontSize,pad:cs.padding,parent:R(e.parentElement.getBoundingClientRect()),pw:getComputedStyle(e.parentElement).flexWrap,kids:[...e.parentElement.children].map(k=>k.className+' '+R(k.getBoundingClientRect()))}); }));
 await b.close(); })();
