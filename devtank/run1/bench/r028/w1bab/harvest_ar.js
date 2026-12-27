/* harvest.js <out.json>: every visible Latin-letter string (text and attributes) per window of my list, through its tabs, plus gate, home, wizard, toasts raised */
const {chromium}=require('playwright'),fs=require('fs');const B=process.env.BASE,T=JSON.parse(process.env.TOKS);
const IDS='store engines mcp terminal vscode devices sovconn airgap updates backups channels compliance orgchart integrations passwords widgets wall stage'.split(' ');
const grab=(p,sel)=>p.evaluate(sel=>{const out=[];const shown=e=>e.checkVisibility()&&e.getClientRects().length;
 for(const root of document.querySelectorAll(sel)){for(const e of [root,...root.querySelectorAll('*')]){if(e.closest('script,style,svg,[data-user],[data-langswitch],[translate="no"],.xterm,.monaco-editor')||!shown(e))continue;
  for(const n of e.childNodes)if(n.nodeType===3&&/[A-Za-z]/.test(n.nodeValue)&&!/[\u0600-\u06ff]/.test(n.nodeValue))out.push(n.nodeValue.replace(/\s+/g,' ').trim());
  for(const a of ['placeholder','aria-label','title','data-tip'])if(/[A-Za-z]/.test(e.getAttribute(a)||'')&&!/[\u0600-\u06ff]/.test(e.getAttribute(a)))out.push(e.getAttribute(a).replace(/\s+/g,' ').trim());}}return out;},sel);
(async()=>{const b=await chromium.launch({args:['--no-proxy-server']});const c=await b.newContext({viewport:{width:1280,height:800},extraHTTPHeaders:{Authorization:'Bearer '+T.ada}});const p=await c.newPage();
const mark=p=>p.evaluate(()=>{for(const d of document.querySelectorAll('.win[data-id="store"] .sx-src:is(.r,.c,.u)')){const c=d.closest('.sx-card');if(c)c.querySelectorAll('.sx-d,.sx-cn b,.sx-ico').forEach(e=>e.setAttribute('translate','no'));}});const R={};const add=(k,a)=>{R[k]=R[k]||new Set();a.forEach(x=>R[k].add(x));};
await p.addInitScript(()=>localStorage.setItem('aurora.lang','ar'));await p.goto(B+'/');await p.waitForTimeout(1500);add('gate',await grab(p,'#gate'));await p.locator('#gate .btn').first().click();await p.waitForTimeout(2500);
await mark(p);add('home',await grab(p,'body'));
const close=async()=>{await p.evaluate(()=>document.querySelectorAll('.win [aria-label="Close"],.win [aria-label="إغلاق"]').forEach(x=>x.click()));await p.waitForTimeout(150);};
for(const id of IDS){await close();await p.evaluate(id=>AURORA_OPEN(id),id);await p.waitForTimeout(500);await mark(p);const sel='.win[data-id="'+id+'"]';add(id,await grab(p,sel));
 const n=await p.evaluate(s=>{const w=document.querySelector(s);if(!w)return 0;const t=[...w.querySelectorAll('[role=tab],.sb button,.side button,nav button,.seg button,.tabs button,[data-tab],[data-view],[data-sec],[data-nav]')];t.forEach((e,i)=>e.setAttribute('data-hv',i));return t.length;},sel);
 for(let i=0;i<Math.min(n,30);i++){const did=await p.evaluate(([s,i])=>{const w=document.querySelector(s);if(!w)return 0;const t=[...w.querySelectorAll('[role=tab],.sb button,.side button,nav button,.seg button,.tabs button,[data-tab],[data-view],[data-sec],[data-nav]')];if(!t[i])return 0;t[i].click();return 1;},[sel,i]);if(!did)continue;await p.waitForTimeout(120);await mark(p);add(id,await grab(p,sel));}
 console.log(id,R[id].size,n);}
/* wizard */
await close();await p.evaluate(()=>{WIZ.reset();WIZ.open();});await p.waitForTimeout(700);
for(const path of [0,1]){await p.evaluate(()=>{WIZ.reset();WIZ.open();});await p.waitForTimeout(500);
if(path){await p.evaluate(()=>{const c=[...document.querySelectorAll('.wz2 [data-wz2]')].filter(e=>e.textContent.includes('أنا فقط'));c[0]&&c[0].click();});await p.waitForTimeout(300);}
for(let i=0;i<16;i++){const ok=await p.evaluate(i=>{const t=[...document.querySelectorAll('.wz2 [data-wz2="goto"]')];if(!t[i])return 0;t[i].click();return 1;},i);if(!ok)break;await p.waitForTimeout(350);add('setup',await grab(p,'.win[data-id="setup"]'));}}
console.log('setup',R.setup.size);
const o={};for(const k in R)o[k]=[...R[k]];fs.writeFileSync(process.argv[2],JSON.stringify(o,null,0));
const u=new Set(Object.values(o).flat());console.log('unique',u.size);await b.close();})();
