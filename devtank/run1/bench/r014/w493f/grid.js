const {chromium}=require('/opt/node22/lib/node_modules/playwright'),fs=require('fs');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1440,height:900}});
const im=fs.readdirSync('.').filter(f=>f.endsWith('.png')&&f!=='grid.png').sort().map(f=>`<div style="position:relative"><img width=720 src="data:image/png;base64,${fs.readFileSync(f).toString('base64')}"><b style="position:absolute;left:0;bottom:0;background:#ff0;color:#000">${f}</b></div>`);
await p.setContent('<body style="margin:0;display:grid;grid-template-columns:720px 720px">'+im.join(''));await p.screenshot({path:'grid.png'});await b.close();})();
