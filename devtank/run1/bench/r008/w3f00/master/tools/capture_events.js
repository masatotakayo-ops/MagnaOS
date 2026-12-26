// Run the mockup, record every event it emits from all "demo event" commands. Usage: node capture.js mockup.html out.json
const { execSync } = require('child_process');
const { chromium } = require(execSync('npm root -g').toString().trim() + '/playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + require('path').resolve(process.argv[2]) + '?noboot'); await p.waitForTimeout(1500);
  const out = await p.evaluate(async () => {
    const seen = []; AUR.on('x', () => {}); AUR.on('*', e => seen.push({ type: e.type, data: JSON.parse(JSON.stringify(e.data)) }));
    const cmds = AUR.cmds.flatMap(f => f() || []).filter(c => /demo event|budget warning|policy block/i.test(c.l));
    for (const c of cmds) c.r();
    await new Promise(r => setTimeout(r, 3000));
    return seen;
  });
  require('fs').writeFileSync(process.argv[3], JSON.stringify(out, null, 1)); console.log('captured', out.length); await b.close();
})();
