// node warn_view.js <slice ip> <token file> <request> <shot.png>
// A person's browser on the running staging page: types the request and the start approval in the page's own
// command bar, then reads Decide. A local forwarder adds the token, because staging has no sign-in page.
const {chromium}=require('/opt/node22/lib/node_modules/playwright'); const http=require('http'), fs=require('fs');
const [ip,tokfile,TEXT,SHOT]=process.argv.slice(2); const token=fs.readFileSync(tokfile,'utf8').trim();
const fwd=http.createServer((q,res)=>{ if(process.env.DEBUG) console.log('REQ',q.method,q.url); const u=http.request({host:ip,port:8765,path:q.url,method:q.method,
  headers:{...q.headers,host:'slice:8765',authorization:'Bearer '+token}},r=>{ res.writeHead(r.statusCode,r.headers); r.pipe(res); });
  u.on('error',()=>{res.statusCode=502;res.end();}); q.pipe(u); });
let fails=0; const check=(n,ok,seen)=>{ if(!ok) fails++; console.log((ok?'PASS ':'FAIL ')+n+' '+JSON.stringify(seen)); };
fwd.listen(0,'127.0.0.1',async()=>{ const url='http://127.0.0.1:'+fwd.address().port; const b=await chromium.launch();
 try{
 const c=await b.newContext({viewport:{width:1440,height:900}}); await c.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort());
 const open_=async()=>{ const p=await c.newPage(); const errors=[]; p.on('pageerror',e=>errors.push(String(e)));
   await p.goto(url+'/?noboot'); await p.waitForFunction(()=>window.SLICE); await p.click('#enter'); await p.waitForTimeout(2000);
   await p.evaluate(()=>{ window.TOASTS=[]; new MutationObserver(()=>{ for(const t of document.querySelectorAll('#toasts .toast')){ const s=t.innerText.replace(/\s+/g,' '); if(/Budget at|close to its budget/.test(s)&&!TOASTS.includes(s)) TOASTS.push(s); } }).observe(document.body,{childList:true,subtree:true}); });
   return {p,errors}; };
 const cards=p=>p.evaluate(()=>{ open('decide'); upd('decide'); return [...document.querySelectorAll('[data-slice-warn]')].map(e=>e.innerText.replace(/\s+/g,' ')); });
 const type=async(p,t)=>{ const got=p.waitForResponse(r=>r.url().includes('/state?after='),{timeout:8000}).then(()=>true,()=>false); await p.keyboard.press('Control+k'); await p.fill('#cmdIn',t); await p.press('#cmdIn','Enter'); const sent=await got; await p.waitForTimeout(1200); return sent; };
 const {p,errors}=await open_(); await type(p,'show status');
 const before=await cards(p);            // earlier warnings of this desktop's history are replayed too
 await p.evaluate(()=>{ TOASTS.length=0; });
 await type(p,TEXT+'.'); const asked=await cards(p);
 await type(p,'approve the start'); const after=await cards(p); const toasts=await p.evaluate(()=>TOASTS);
 const fresh=after.filter(x=>!before.includes(x));
 check('Decide shows one new warning card after the start approval',asked.length===before.length&&fresh.length===1&&/Budget at 80 percent/.test(fresh[0]||''),{before:before.length,asked:asked.length,after:after.length,fresh});
 check('a toast says it too',toasts.some(t=>/Budget at 80 percent/.test(t)),toasts);
 await p.locator('[data-slice-warn]').last().scrollIntoViewIfNeeded().catch(()=>{}); await p.screenshot({path:SHOT});
 await type(p,'approve the send');
 check('no page error',errors.length===0,errors);
 console.log('NOTE warning cards after the job finished (earlier jobs included): '+(await cards(p)).length);
 console.log('NOTE the same request typed again word for word reaches AURORA: '+await type(p,TEXT));
 const q=await open_(); const idle=await cards(q.p);   // a page opened and left alone
 console.log('NOTE warning cards on a freshly opened page before the person does anything: '+idle.length);
 }catch(e){ check('browser run finished',false,String(e).slice(0,300)); }
 await b.close(); fwd.close(); console.log('warn_view: '+(fails?fails+' failed':'all passed')); process.exit(fails?1:0); });
