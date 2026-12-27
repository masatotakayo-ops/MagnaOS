/* walk.js against local.py instead of a stack */
const net=require('net'); const port=+new URL(process.env.BASE).port; const o=net.connect; net.connect=(a,b,...r)=>a===8765?o.call(net,port,'127.0.0.1'):o.call(net,a,b,...r);
process.env.PW='x'; process.argv=[process.argv[0],'walk.js','x','walk'];
const {chromium}=require('playwright'); const L=chromium.launch.bind(chromium);
chromium.launch=async o=>{ const b=await L(o); const nc=b.newContext.bind(b); b.newContext=async opt=>{ const c=await nc(opt); const np=c.newPage.bind(c); c.newPage=async()=>{ const p=await np(); const g=p.goto.bind(p); p.fill=((f)=>async(s,v,...r)=>/name=(username|password)/.test(s)?null:f(s,v,...r))(p.fill.bind(p)); p.waitForNavigation=async()=>{}; const cl=p.click.bind(p); p.click=async(s,...r)=>s==='button[type=submit]'?null:cl(s,...r); return p; }; return c; }; return b; };
require('./walk.js');
