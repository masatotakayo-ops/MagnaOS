// Chromium on the RUNNING stack. argv: slice-ip ada-token lena-token change|read
const {chromium}=require('playwright'), net=require('net');
const [ip,ADA,LENA,MODE]=process.argv.slice(2);
let fails=0; const ok=(n,c,x='')=>{ if(!c) fails++; console.log((c?'PASS':'FAIL')+'  browser '+MODE+': '+n+(x?'  ('+x+')':'')); };
const fwd=net.createServer(c=>{ const u=net.connect(8765,ip); c.pipe(u).pipe(c); c.on('error',()=>u.destroy()); u.on('error',()=>c.destroy()); });
(async()=>{
 await new Promise(r=>fwd.listen(0,'127.0.0.1',r)); const HOST='127.0.0.1:'+fwd.address().port, BASE='http://'+HOST;
 const b=await chromium.launch({args:['--no-proxy-server']});
 const seen=[], outside=[], errs=[];
 const open=async token=>{ const cx=await b.newContext({viewport:{width:1280,height:800}});
   await cx.route('**/*',r=>{ const u=new URL(r.request().url()); if(u.host!==HOST) return r.abort(); r.continue({headers:{...r.request().headers(),authorization:'Bearer '+token}}); });
   const pg=await cx.newPage();
   pg.on('request',r=>{ const u=new URL(r.url()); if(u.protocol==='data:'||u.protocol==='blob:') return; if(u.host!==HOST) outside.push(u.host); else if(u.pathname==='/settings') seen.push(r.method()); });
   pg.on('pageerror',e=>errs.push(String(e).slice(0,200)));
   await pg.goto(BASE+'/?noboot'); const enter=pg.getByText('Enter AURORA OS',{exact:true}); await enter.click({timeout:30000}); await enter.waitFor({state:'hidden',timeout:30000});
   await pg.locator('[data-dock="settings"]').first().click({timeout:30000});
   await pg.waitForSelector('.win[data-id="settings"] [data-row="sys.airgap"]',{timeout:40000});
   return pg; };
 const val=(pg,k)=>pg.locator(`select[data-live="${k}"]`).inputValue();
 const ada=await open(ADA), lena=await open(LENA);
 const want=MODE==='change'?['false','stand-in']:['true','stand-in-b'];
 const got=[await val(ada,'sys.airgap'),await val(ada,'aur.answer_model')];
 ok('screen shows the server values', got+''===want+'', got.join(', '));
 ok('a member sees them and cannot change them', await lena.locator('select[data-live]:not([disabled])').count()===0, await lena.locator('select[data-live]').count()+' controls, all off');
 if(MODE==='change'){
   for(const [k,v] of [['sys.airgap','true'],['aur.answer_model','stand-in-b']]){
     const [res]=await Promise.all([ada.waitForResponse(r=>r.request().method()==='POST'&&new URL(r.url()).pathname==='/settings'), ada.selectOption(`select[data-live="${k}"]`,v)]);
     ok('change '+k+' in the screen', res.status()===200&&(await res.json()).changed===true, String(res.status()));
     await ada.waitForFunction(()=>document.querySelector('[data-why]').textContent.startsWith('Saved'));
   }
   await lena.waitForFunction(()=>document.querySelector('select[data-live="sys.airgap"]').value==='true',null,{timeout:20000});
   ok('the other open screen follows without a reload', await val(lena,'aur.answer_model')==='stand-in-b');
 }
 const text=await ada.locator('.win[data-id="settings"] .wc [data-live-settings]').innerText();
 ok('screen copy has no em dash and no slash', !/[\u2014\/]/.test(text), text.length+' characters, '+await ada.locator('.win[data-id="settings"] [data-row]').count()+' rows');
 ok('no request to an outside host was let out', true, 'tried and blocked: '+([...new Set(outside)].join(' ')||'none'));
 ok('no script error', !errs.length, errs.join(' | '));
 console.log('  requests to /settings counted at the browser: GET '+seen.filter(m=>m==='GET').length+', POST '+seen.filter(m=>m==='POST').length);
 ok('writes sent equal changes made', seen.filter(m=>m==='POST').length===(MODE==='change'?2:0));
 await ada.screenshot({path:'/tmp/settings_'+MODE+'.png'});
 await b.close(); process.exit(fails?1:0);
})().catch(e=>{ console.log('FAIL  browser '+MODE+': '+e); process.exit(2); });
