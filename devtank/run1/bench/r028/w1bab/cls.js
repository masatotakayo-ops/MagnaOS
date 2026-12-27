const {chromium}=require('playwright');const B=process.env.BASE,T=JSON.parse(process.env.TOKS);
(async()=>{const b=await chromium.launch({args:['--no-proxy-server']});const c=await b.newContext({viewport:{width:1280,height:800},extraHTTPHeaders:{Authorization:'Bearer '+T.ada}});const p=await c.newPage();
await p.goto(B+'/');await p.waitForTimeout(1500);await p.locator('#gate .btn').first().click();await p.waitForTimeout(2000);
for(const [id,words] of [['vscode',['ZONE5_TARGET =','[08:42:10] Python','loader.py']],['terminal',['Type help','Connected to']],['setup',['Continue','Back']],['passwords',['•••• •••• 31be']]]){
if(id==='setup')await p.evaluate(()=>{WIZ.reset();WIZ.open();});else await p.evaluate(id=>AURORA_OPEN(id),id);await p.waitForTimeout(900);
console.log(id,await p.evaluate(([id,ws])=>ws.map(t=>{const w=document.querySelector('.win[data-id="'+id+'"]')||document.body;const e=[...w.querySelectorAll('*')].find(e=>[...e.childNodes].some(n=>n.nodeType===3&&n.nodeValue.includes(t)));if(!e)return t+': none';let s=[];for(let a=e;a&&a!==w;a=a.parentElement)s.push(a.tagName+'.'+a.className+(a.dataset.wz2?'[wz2='+a.dataset.wz2+']':''));return t+': '+s.slice(0,5).join(' < ');}),[id,words]));}
await b.close();})();
