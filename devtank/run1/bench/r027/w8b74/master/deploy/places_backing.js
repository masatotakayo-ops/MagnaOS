// The probe: is a window backed by its GET, or is it mockup data? For each window it asks four things.
// env PROJECT, DEPLOY (folder of compose.yaml and .env), PW. To probe another screen, add a row to ROWS.
const L=require('./places_lib');
const ROWS=[ // app, its GET, text that exists only in the mockup's sample data
 ['inbox','/inbox',/lot 4472|Northwind|Sorted by Inbox agent|Kenji|fixture rev C/i],
 ['calendar','/calendar',/Christmas Day|Dec 21 to 25|Oven 2|Gmail|Cisco Webex/i],
 ['files','/files',/Invoice Matcher|december\.json|\.toml|\.agents|README|\.csv/i]];
(async()=>{ const b=await L.start(), p=await L.signIn(b,'lena','plant');
 for(const [app,path,sample] of ROWS){ let asked=0; const count=r=>{ if(new URL(r.url()).pathname===path) asked++; }; p.on('request',count);
  await L.show(p,app); await p.waitForTimeout(1500); const open=await L.winText(p);
  L.ok(app+': the window asks '+path, asked>0, asked+' requests');
  L.ok(app+': no mockup sample on screen', !sample.test(open), (open.match(sample)||[''])[0]);
  const re=u=>u.pathname===path; await p.route(re,r=>r.abort()); await L.show(p,app); const shut=await L.winText(p);
  const box=await p.evaluate(a=>{ const e=document.querySelector(`.win [data-pl="${a}"]`); return e?{rows:e.querySelectorAll('[data-pl-item]').length,down:!!e.querySelector('[data-pl-down]')}:null; },app);
  L.ok(app+': with its GET blocked it says unavailable and keeps no row', !!box&&box.down&&box.rows===0&&!sample.test(shut), box?JSON.stringify(box):shut.slice(0,120));
  await p.unroute(re); const back=await L.until(p,async()=>!(await p.$(`.win [data-pl="${app}"] [data-pl-down]`))&&!!(await p.$(`.win [data-pl="${app}"] [data-pl-sources]`)),12);
  L.ok(app+': it comes back when the GET works again', !!back); p.off('request',count); }
 await b.close(); L.done(); process.exit(0); })().catch(e=>{ console.log('FAIL  crashed '+e.message.slice(0,300)); process.exit(1); });
