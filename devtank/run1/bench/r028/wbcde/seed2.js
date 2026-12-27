const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--no-proxy-server']}), c=await b.newContext(), p=await c.newPage(); await p.goto(process.env.BASE+'/'); await p.fill('[name=username]','lena'); await p.fill('[name=password]',process.env.PW); await Promise.all([p.waitForNavigation(),p.click('button[type=submit]')]); await p.waitForTimeout(1500);
 for(const [path,body] of [['/files',{desktop:'plant',project:'home',path:'notes.txt',content:'Reflow notes'}],['/team/post',{desktop:'plant',group:'line-two',text:'@Yield Analyst what is late?'}]])
  console.log(path, await p.evaluate(async([u,a])=>{ const r=await fetch(u,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(a)}); return r.status+' '+(await r.text()).slice(0,200); },[path,body]));
 await b.close(); })().catch(e=>{ console.log(String(e)); process.exit(1); });
