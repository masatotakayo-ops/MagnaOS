// The served page + screen script against a canned /settings (no Docker). argv: html-file
const {chromium}=require('playwright'), http=require('http'), fs=require('fs');
const html=fs.readFileSync(process.argv[2]); let value=false;
const rows=()=>({settings:[{key:'sys.airgap',label:'Air-gapped mode',type:'bool',value,read_by:'x',locked:false,can_change:true}],workspace_head:'h'+value});
const s=http.createServer((q,r)=>{ if(q.url.split('?')[0]==='/'){ r.setHeader('content-type','text/html; charset=utf-8'); return r.end(html); }
  if(q.url==='/settings'){ if(q.method==='POST'){ value=true; return r.end('{"changed":true}'); } return r.end(JSON.stringify(rows())); } r.statusCode=404; r.end('{}'); });
(async()=>{ await new Promise(f=>s.listen(0,'127.0.0.1',f)); const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1280,height:800}});
  await pg.route('**/*',r=>new URL(r.request().url()).hostname==='127.0.0.1'?r.continue():r.abort()); const errs=[]; pg.on('pageerror',e=>errs.push(String(e).slice(0,300)));
  await pg.goto('http://127.0.0.1:'+s.address().port+'/?noboot'); await pg.waitForTimeout(3000);
  console.log('dock buttons', await pg.locator('[data-dock="settings"]').count()); await pg.locator('[data-dock="settings"]').first().evaluate(e=>e.click()); await pg.waitForTimeout(3000);
  console.log('fonts',await pg.evaluate(()=>[...new Set([...document.querySelectorAll('[data-live-settings], [data-live-settings] *')].filter(e=>e.tagName!=='OPTION').map(e=>e.tagName+' '+getComputedStyle(e).fontFamily.split(',')[0]+' '+getComputedStyle(e).fontWeight))])); console.log('window', await pg.locator('.win[data-id="settings"]').count(), 'live', await pg.locator('[data-live-settings]').count(), 'row', await pg.locator('[data-row]').count(), 'errors', errs);
  console.log((await pg.locator('.win[data-id="settings"] .wc').innerText().catch(e=>String(e))).slice(0,300));
  if(await pg.locator('select[data-live]').count()){ await pg.locator('select[data-live]').selectOption('true',{force:true}); await pg.waitForTimeout(1500); console.log((await pg.locator('[data-why]').innerText())); }
  await b.close(); s.close(); })();
