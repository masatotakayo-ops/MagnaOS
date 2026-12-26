// Load the fixed mockup and drive the changed emit sites by real clicks, plus every demo event. Usage: node runtime.js mockup.html out.json
const { execSync } = require('child_process');
const { chromium } = require(execSync('npm root -g').toString().trim() + '/playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1600, height: 1000 } });
  const errors = []; p.on('pageerror', e => errors.push(e.message));
  await p.goto('file://' + require('path').resolve(process.argv[2]) + '?noboot'); await p.waitForTimeout(1500);
  await p.evaluate(() => { window.SEEN = []; window.PHASE = 'load'; AUR.on('*', e => SEEN.push({ phase: PHASE, type: e.type, data: JSON.parse(JSON.stringify(e.data)) })); });
  const phase = n => p.evaluate(n => { PHASE = n; }, n);
  await p.waitForTimeout(10500);
  const click = sel => p.evaluate(sel => { const e = document.querySelector(sel); if (!e) return false; e.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true })); return true; }, sel);
  const did = {};
  await phase('demo');
  await p.evaluate(() => AUR.cmds.flatMap(f => f() || []).filter(c => /demo event|budget warning|policy block/i.test(c.l)).forEach(c => c.r()));
  await p.waitForTimeout(2000);
  await phase('inbox'); await p.evaluate(() => open('inbox')); await p.waitForTimeout(800);
  did.inbox = await click('[data-ucact="job"]:not([disabled])'); await p.waitForTimeout(300);
  await phase('meeting'); await p.evaluate(() => open('meetings')); await p.waitForTimeout(800);
  did.meeting = await p.evaluate(async () => {
    for (const row of [...document.querySelectorAll('.uc-mrow.rec')]) {
      if (document.querySelector('[data-ucjobs]')) break;
      row.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true })); await new Promise(r => setTimeout(r, 100)); }
    const b = document.querySelector('[data-ucjobs]'); if (!b) return false; b.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true })); return true; });
  await p.waitForTimeout(300);
  await phase('reaction'); await p.evaluate(() => open('groups')); await p.waitForTimeout(800);
  did.approve = false; did.react = false;
  for (const g of await p.evaluate(() => [...document.querySelectorAll('[data-tmg]')].map(e => e.dataset.tmg))) {
    await click(`[data-tmg="${g}"]`); await p.waitForTimeout(200);
    if (!did.approve && await click('[data-tmappr]')) did.approve = true;
    if (!did.react) did.react = await p.evaluate(() => { const bs = [...document.querySelectorAll('[data-tmrxadd]')];
      for (const b of bs) { const n = SEEN.length; b.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true })); if (SEEN.slice(n).some(e => e.type === 'reaction.add')) return true; } return false; });
    if (did.approve && did.react) break; }
  require('fs').writeFileSync(process.argv[3], JSON.stringify({ did, errors, events: await p.evaluate(() => SEEN) }, null, 1)); await b.close();
})();
