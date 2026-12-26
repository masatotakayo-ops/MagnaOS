// story.example.js: the film of the telekinesis run, kept as a worked example.
// The first four scenes are the engine's ready scenes. Everything after them was drawn for this idea:
// a force scale, the mechanism, number cards, three columns, the catches, the bench test and the close.
// A new run copies the pattern, not the pictures: each idea gets its own diagrams.
sceneTitle({ art: (d, cv, t1) => {
  const g = S('g', {}, cv); fade(g, 0.5, .7);
  const hx = 1300, hy = 450;
  S('circle', { cx: hx, cy: hy, r: 98, fill: '#fff', stroke: C.ink, 'stroke-width': 4 }, g);
  const bi = icon(d, 'brain', hx - 52, hy - 52, 104, C.blue); fade(bi, 0.5, .7);
  [160, 215, 270].forEach((r, k) => {
    const a0 = (18 - 22) * Math.PI / 180, a1 = (18 + 22) * Math.PI / 180;
    const p = S('path', { d: `M${hx + r * Math.cos(a0)} ${hy + r * Math.sin(a0)} A${r} ${r} 0 0 1 ${hx + r * Math.cos(a1)} ${hy + r * Math.sin(a1)}`, stroke: C.blue, 'stroke-width': 5, fill: 'none', 'stroke-linecap': 'round', opacity: 0 }, cv);
    for (let t = 1.0 + k * 0.28; t < t1 + 0.1 - 1.6; t += 1.9) tl.fromTo(p, { opacity: 0 }, { opacity: .95, duration: .45, ease: 'sine.out', immediateRender: false }, t).to(p, { opacity: 0, duration: .8, ease: 'sine.in' }, t + .5);
  });
  S('line', { x1: 1520, y1: 640, x2: 1810, y2: 640, stroke: C.ink, 'stroke-width': 5, 'stroke-linecap': 'round' }, g);
  S('line', { x1: 1560, y1: 640, x2: 1560, y2: 760, stroke: C.ink, 'stroke-width': 4 }, g); S('line', { x1: 1770, y1: 640, x2: 1770, y2: 760, stroke: C.ink, 'stroke-width': 4 }, g);
  const ob = S('rect', { x: 1642, y: 592, width: 46, height: 46, rx: 10, fill: C.ink }, g);
  tl.to(ob, { x: 9, duration: .09, repeat: 9, yoyo: true, ease: 'sine.inOut' }, 3.4).to(ob, { x: 9, duration: .09, repeat: 9, yoyo: true, ease: 'sine.inOut' }, 8.6);
  show(tx(cv, 1665, 560, '?', { s: 72, w: 800, f: C.blue, a: 'middle', disp: 1 }), 1.3);
} });
sceneMethod();
sceneRoles();
sceneGates({ next: 'f1.ask' });

/* ---------- 4. Mind alone ---------- */
{
  const { d, cv } = shot('04 &nbsp;·&nbsp; Finding 1', null, T('f1.ask'), T('f2.but') - 0.1);
  show(H(d, 'abs head', {}, 'The mind alone cannot do it'), T('f1.mind') - 0.1);
  const X = e => 200 + 152 * (e + 12), sup = { '-': '⁻', 0: '⁰', 1: '¹', 2: '²', 3: '³', 4: '⁴', 5: '⁵', 6: '⁶', 7: '⁷', 8: '⁸', 9: '⁹' };
  const ax = S('g', {}, cv); S('line', { x1: 200, y1: 560, x2: 1720, y2: 560, stroke: C.ink, 'stroke-width': 3 }, ax);
  for (let e = -12; e <= -2; e++) { S('line', { x1: X(e), y1: 548, x2: X(e), y2: 572, stroke: C.ink, 'stroke-width': 3 }, ax); tx(ax, X(e), 616, '10' + String(e).split('').map(c => sup[c]).join(''), { s: 21, f: C.mute, a: 'middle' }); }
  tx(ax, 200, 660, 'Force, in newtons. Each step to the right is ten times stronger.', { s: 22, f: C.mute }); fade(ax, T('f1.mind') + 0.5, .6);
  const xb0 = X(Math.log10(1.4e-12)), xb1 = X(Math.log10(1.4e-11)), xn = X(Math.log10(9.81e-3));
  const gb = S('g', {}, cv); S('rect', { x: xb0, y: 533, width: xb1 - xb0, height: 54, rx: 12, fill: C.blue }, gb); tx(gb, xb0, 450, 'What a brain’s own field can do', { s: 30, w: 700 }); tx(gb, xb0, 486, 'pull on a 1 gram magnet at the scalp', { s: 22, f: C.mute }); show(gb, W('f1.field', 'brain') - 0.6);
  const gn = S('g', {}, cv); S('line', { x1: xn, y1: 512, x2: xn, y2: 586, stroke: C.ink, 'stroke-width': 7, 'stroke-linecap': 'round' }, gn); tx(gn, xn, 450, 'What lifting 1 gram needs', { s: 30, w: 700, a: 'end' }); tx(gn, xn, 486, 'about 0.01 newtons', { s: 22, f: C.mute, a: 'end' }); show(gn, W('f1.field', 'lift') - 0.3);
  const br = S('path', { d: `M${xb1 + 14} 720 L${xb1 + 14} 745 L${xn - 8} 745 L${xn - 8} 720`, stroke: C.red, 'stroke-width': 4, fill: 'none', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, cv); draw(br, W('f1.field', 'billion') - 0.4, 1.1);
  show(tx(cv, (xb1 + xn) / 2, 806, 'a billion to ten billion times too weak', { s: 44, w: 800, f: C.red, a: 'middle', disp: 1 }), W('f1.field', 'billion') + 0.1);
  const st = H(d, 'abs', { left: '1330px', top: '205px', border: '5px solid ' + C.red, color: C.red, borderRadius: '14px', padding: '10px 30px', fontSize: '46px', fontWeight: 800, letterSpacing: '4px', textTransform: 'uppercase', transform: 'rotate(-5deg)' }, 'Route closed');
  tl.fromTo(st, { autoAlpha: 0, scale: 1.5 }, { autoAlpha: 1, scale: 1, duration: .3, ease: 'power3.in' }, T('f1.closed') + 0.25);
  show(H(d, 'abs sub', { left: '110px', top: '186px', fontSize: '24px' }, 'Strict repeats of mind-over-matter studies found no effect'), T('f1.field') + 0.3);
}

/* ---------- 5. Machine in the middle ---------- */
{
  const { d, cv } = shot('05 &nbsp;·&nbsp; Finding 2', 'A machine in the middle can', T('f2.but'), T('num.intro') - 0.1);
  // arm and band
  const arm = S('g', {}, cv); S('rect', { x: 468, y: 583, width: 124, height: 70, rx: 35, fill: C.skin, stroke: C.ink, 'stroke-width': 3 }, arm); S('rect', { x: 110, y: 575, width: 390, height: 86, rx: 43, fill: C.skin, stroke: C.ink, 'stroke-width': 3 }, arm); show(arm, T('f2.band') - 0.2);
  const band = S('g', {}, cv); S('rect', { x: 392, y: 563, width: 56, height: 110, rx: 12, fill: C.blue }, band); [590, 618, 646].forEach(y => S('circle', { cx: 420, cy: y, r: 5, fill: '#fff' }, band)); show(band, W('f2.band', 'band') - 0.3, { y: 0, sc: .7, e: 'back.out(1.8)' });
  show(tx(cv, 110, 722, 'Wrist band', { s: 28, w: 700 }), W('f2.band', 'band')); show(tx(cv, 110, 756, 'reads the electrical signals of the forearm muscles', { s: 21, f: C.mute }), W('f2.band', 'reads'));
  // signal strip
  const tSig = W('f2.band', 'reads') - 0.3; draw(S('line', { x1: 420, y1: 560, x2: 420, y2: 484, stroke: C.blue, 'stroke-width': 3, 'stroke-linecap': 'round' }, cv), tSig, .4);
  const strip = S('g', {}, cv); S('rect', { x: 110, y: 330, width: 480, height: 150, rx: 16, fill: '#fff', stroke: C.line, 'stroke-width': 3 }, strip); tx(strip, 130, 360, 'muscle signals', { s: 18, w: 600, f: C.mute }); show(strip, tSig + .2);
  const cp = S('clipPath', { id: 'cps' }, cv); S('rect', { x: 122, y: 366, width: 456, height: 106 }, cp);
  const wg = S('g', { 'clip-path': 'url(#cps)' }, cv), wv = S('g', {}, wg); let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647; let pts = '';
  for (let x = 0; x <= 1500; x += 5) { const ph = (x % 300) / 300, amp = 5 + 40 * Math.exp(-Math.pow((ph - .5) / .16, 2)); pts += (x == 0 ? 'M' : 'L') + (122 + x) + ' ' + (420 + (rnd() - .5) * 2 * amp).toFixed(1); }
  S('path', { d: pts, stroke: C.blue, 'stroke-width': 2.5, fill: 'none', 'stroke-linejoin': 'round' }, wv); fade(wg, tSig + .4); tl.fromTo(wv, { x: 0 }, { x: -1040, duration: T('num.intro') - tSig, ease: 'none' }, tSig + .4);
  // software
  const tSw = T('f2.software') - 0.2; show(arrow(cv, 598, 405, 678, 405, C.ink), tSw, { y: 0 });
  const sw = S('g', {}, cv); S('rect', { x: 690, y: 320, width: 280, height: 170, rx: 20, fill: '#fff', stroke: C.ink, 'stroke-width': 3 }, sw); tx(sw, 782, 384, 'Software', { s: 30, w: 700 }); tx(sw, 716, 436, 'turns the signals into', { s: 21, f: C.mute }); tx(sw, 716, 464, 'move commands', { s: 21, f: C.mute }); show(sw, tSw + .15); show(icon(d, 'cpu', 716, 348, 50, C.blue), tSw + .15);
  const tCmd = W('f2.software', 'move') - 0.2; show(arrow(cv, 980, 405, 1086, 405, C.blue), tCmd, { y: 0 }); show(tx(cv, 1033, 382, 'commands', { s: 19, w: 700, f: C.blue, a: 'middle' }), tCmd);
  // rig
  const tRig = W('f2.coil', 'table') - 0.9, rig = S('g', {}, cv);
  S('line', { x1: 1100, y1: 300, x2: 1100, y2: 800, stroke: C.ink, 'stroke-width': 5 }, rig); S('line', { x1: 1790, y1: 300, x2: 1790, y2: 800, stroke: C.ink, 'stroke-width': 5 }, rig);
  S('rect', { x: 1090, y: 294, width: 710, height: 16, rx: 8, fill: C.ink }, rig); S('line', { x1: 1066, y1: 800, x2: 1824, y2: 800, stroke: C.ink, 'stroke-width': 6, 'stroke-linecap': 'round' }, rig); show(rig, tRig, { y: 0 });
  const mv = S('g', {}, cv), cx = 1290;
  const car = S('g', {}, mv); S('rect', { x: cx - 95, y: 310, width: 190, height: 62, rx: 12, fill: C.ink }, car); for (let k = 0; k < 7; k++) S('line', { x1: cx - 60 + k * 20, y1: 324, x2: cx - 60 + k * 20, y2: 358, stroke: '#fff', 'stroke-width': 3, opacity: .45 }, car); S('rect', { x: cx - 72, y: 372, width: 144, height: 24, rx: 9, fill: C.blue }, car);
  show(car, W('f2.coil', 'coil') - 0.3, { y: -14 });
  const fl = S('g', {}, mv); [[-44, -12], [0, 0], [44, 12]].forEach(([a, b]) => S('path', { d: `M${cx + a} 402 Q${cx + a * 0.9} 510 ${cx + b} 614`, stroke: C.blue, 'stroke-width': 3, fill: 'none', 'stroke-dasharray': '5 9', 'stroke-linecap': 'round', opacity: .8 }, fl)); fade(fl, W('f2.coil', 'magnetic') - 0.3, .5);
  const ob = S('g', {}, mv); S('rect', { x: cx - 21, y: 618, width: 42, height: 42, rx: 11, fill: C.skin, stroke: C.ink, 'stroke-width': 3 }, ob); S('rect', { x: cx - 9, y: 633, width: 18, height: 12, rx: 3, fill: C.ink }, ob);
  tl.fromTo(ob, { autoAlpha: 0, y: 138 }, { autoAlpha: 1, duration: .3, ease: 'none' }, W('f2.coil', 'holds') - 0.4).to(ob, { y: 0, duration: .9, ease: 'power2.out' }, W('f2.coil', 'holds') - 0.1);
  show(tx(cv, 1100, 268, 'Coil on a moving carriage', { s: 24, w: 700 }), W('f2.coil', 'coil'));
  show(tx(cv, 1100, 850, 'The object: 0.1 gram, with a small magnet inside', { s: 22, f: C.mute }), W('f2.coil', 'small') - 0.2);
  const tGo = W('f2.travel', 'travels') - 0.5; tl.to(mv, { x: 310, duration: 2.1, ease: 'power2.inOut' }, tGo);
  const dim = S('g', {}, cv); S('path', { d: 'M1290 722 L1290 748 M1290 735 L1600 735 M1600 722 L1600 748', stroke: C.ink, 'stroke-width': 3, fill: 'none', 'stroke-linecap': 'round' }, dim); tx(dim, 1445, 774, '10 cm', { s: 24, w: 700, a: 'middle' }); fade(dim, tGo + 1.5, .5);
  const gap = S('g', {}, cv); S('path', { d: 'M1492 408 L1492 606 M1483 420 L1492 408 L1501 420 M1483 594 L1492 606 L1501 594', stroke: C.red, 'stroke-width': 3, fill: 'none', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, gap); tx(gap, 1474, 500, '100 mm of air', { s: 24, w: 700, f: C.red, a: 'end' }); tx(gap, 1474, 530, 'nothing touches it', { s: 20, f: C.mute, a: 'end' }); show(gap, T('f2.touch') - 0.2, { y: 0 });
}

/* ---------- 6. Numbers ---------- */
{
  const { d, cv } = shot('06 &nbsp;·&nbsp; What it can do', 'On paper, here is what it can do', T('num.intro'), T('cost.parts') - 0.1);
  const X = [110, 690, 1270], Y = [225, 565];
  const st = [['weight', '0.1 g', 'the object', 'with a magnet 2 mm wide inside', T('num.object')], ['move', '10 cm', 'of travel', 'left and right, forward and back', T('num.travel')], ['timer', '0.22 s', 'for the software to decide', 'median, on modelled signals', T('num.decide')],
  ['gauge', '76%', 'of moves finish inside 1 second', 'sensible commands<span class="late"> · random ones: 57%</span>', T('num.finish') + 0.6, W('num.finish', 'fifty') - 0.2], ['zap', '472 W', 'to hold the object in the air', 'at 32.8 amps in the coil', T('num.power')], ['shield', '0.45 m', 'guard distance', 'implant safety line reaches 0.36 m', T('num.guard')]];
  st.forEach((q, k) => {
    const x = X[k % 3], y = Y[k / 3 | 0], c = H(d, 'card', { left: x + 'px', top: y + 'px', width: '540px', height: '300px' });
    icon(c, q[0], 34, 30, 46, C.blue); H(c, 'abs num', { left: '34px', top: '84px', fontSize: '96px', lineHeight: '1' }, q[1]);
    H(c, 'abs lab', { left: '36px', top: '200px' }, q[2]); const s = H(c, 'abs sub', { left: '36px', top: '242px' }, q[3]);
    show(c, q[4] - 0.15); if (q[5]) tl.fromTo(s.querySelector('.late'), { opacity: 0 }, { opacity: 1, duration: .3 }, q[5]);
  });
}

/* ---------- 7. Cost, plan, risks ---------- */
{
  const { d, cv } = shot('07 &nbsp;·&nbsp; What it would take', 'Parts, plan and open risks', T('cost.parts'), T('catch.intro') - 0.1);
  const mk = (x, ic, t) => { const c = H(d, 'card', { left: x + 'px', top: '225px', width: '540px', height: '590px' }); icon(c, ic, 34, 30, 46, C.blue); const sv = S('svg', { viewBox: '0 0 540 590', width: 540, height: 590, style: 'position:absolute;left:0;top:0' }, c); show(c, t - 0.15); return { c, sv }; };
  { const { c, sv } = mk(110, 'banknote', T('cost.parts')); const n = H(c, 'abs num', { left: '34px', top: '96px', fontSize: '76px', lineHeight: '1' }, ''); count(n, 33815, W('cost.parts', 'thirty') - 0.6, 1.4, v => 'USD ' + Math.round(v).toLocaleString('en-US'), 1);
    H(c, 'abs lab', { left: '36px', top: '196px' }, 'for one unit, at mid prices'); H(c, 'abs sub', { left: '36px', top: '236px' }, '65 lines in the parts list');
    for (let k = 0; k < 8; k++) { const r = S('rect', { x: 36, y: 310 + k * 31, width: [330, 270, 380, 240, 350, 300, 260, 340][k], height: 13, rx: 6.5, fill: C.soft }, sv), p = S('rect', { x: 430, y: 310 + k * 31, width: 74, height: 13, rx: 6.5, fill: C.line }, sv); tl.fromTo([r, p], { opacity: 0 }, { opacity: 1, duration: .2 }, W('cost.parts', 'sixty') - 0.2 + k * 0.1); } }
  { const { c, sv } = mk(690, 'calendar', T('cost.plan')); const n = H(c, 'abs num', { left: '34px', top: '96px', fontSize: '76px', lineHeight: '1' }, ''); count(n, 33.7, W('cost.plan', 'thirty') - 0.6, 1.3, v => v.toFixed(1) + ' weeks', 1);
    H(c, 'abs lab', { left: '36px', top: '196px' }, 'from first decision to the end'); H(c, 'abs sub', { left: '36px', top: '236px' }, '65 steps, in a fixed order');
    for (let k = 0; k < 65; k++) { const r = S('rect', { x: 36 + (k % 13) * 36.5, y: 320 + (k / 13 | 0) * 44, width: 28, height: 30, rx: 6, fill: C.soft }, sv); tl.to(r, { attr: { fill: C.blue }, duration: .15 }, W('cost.plan', 'sixty') - 0.1 + k * 0.034); } }
  { const { c, sv } = mk(1270, 'triangle-alert', T('cost.risks')); const n = H(c, 'abs num', { left: '34px', top: '96px', fontSize: '76px', lineHeight: '1' }, ''); count(n, 50, W('cost.risks', 'fifty') - 0.4, .9, undefined, 1);
    H(c, 'abs lab', { left: '36px', top: '196px' }, 'open risks'); H(c, 'abs sub', { left: '36px', top: '236px' }, 'each with an owner and a closing test');
    const redset = new Set([2, 5, 7, 11, 12, 16, 19, 21, 24, 27, 28, 31, 33, 36, 38, 41, 44, 46, 49]);
    for (let k = 0; k < 50; k++) { const r = S('circle', { cx: 54 + (k % 10) * 48, cy: 330 + (k / 10 | 0) * 44, r: 14, fill: C.line }, sv); if (redset.has(k)) tl.to(r, { attr: { fill: C.red }, duration: .2 }, T('cost.open') + 0.1 + [...redset].indexOf(k) * 0.05); }
    const w = H(c, 'abs', { left: '36px', top: '530px', fontSize: '19.5px', fontWeight: 700, color: C.red }, '19 cannot be closed by their planned test'); tl.fromTo(w, { autoAlpha: 0 }, { autoAlpha: 1, duration: .3 }, T('cost.open') + 0.2); }
}

/* ---------- 8. Catches ---------- */
{
  const { d, cv } = shot('08 &nbsp;·&nbsp; The catches', 'What is not proven yet', T('catch.intro'), T('next.bench') - 0.1);
  [['hammer', 'Nothing has been built', '0 hardware measurements. Every number is calculated, simulated or taken from published work.', T('catch.built')], ['user-x', 'No person has been recorded', 'The wrist signals come from a computer model. A trial on real people could still stop the project.', T('catch.person')], ['magnet', 'The object must carry a magnet', 'An ordinary object will not move.', T('catch.magnet')]].forEach((q, k) => {
    const c = H(d, 'card', { left: '110px', top: (225 + k * 195) + 'px', width: '1700px', height: '170px' });
    H(c, 'abs', { left: '34px', top: '36px', width: '98px', height: '98px', borderRadius: '50%', background: C.sred }); icon(c, q[0], 58, 60, 50, C.red);
    H(c, 'abs', { left: '166px', top: '34px', fontSize: '40px', fontWeight: 700, letterSpacing: '-0.5px' }, q[1]); H(c, 'abs', { left: '166px', top: '96px', fontSize: '26px', color: C.mute }, q[2]); show(c, q[3] - 0.15);
  });
  show(H(d, 'abs sub', { left: '112px', top: '830px', fontSize: '24px' }, 'Also found by the last exam: two labelling faults in the package, still to be fixed.'), T('catch.ordinary') + 0.4);
}

/* ---------- 9. Next step and close ---------- */
{
  const { d, cv } = shot('09 &nbsp;·&nbsp; The next step', 'The next answer comes from a bench', T('next.bench'), null);
  const fr = S('g', {}, cv); S('line', { x1: 150, y1: 790, x2: 800, y2: 790, stroke: C.ink, 'stroke-width': 6, 'stroke-linecap': 'round' }, fr); S('line', { x1: 210, y1: 790, x2: 210, y2: 262, stroke: C.ink, 'stroke-width': 5 }, fr); S('line', { x1: 210, y1: 264, x2: 482, y2: 264, stroke: C.ink, 'stroke-width': 5, 'stroke-linecap': 'round' }, fr); S('line', { x1: 480, y1: 264, x2: 480, y2: 300, stroke: C.ink, 'stroke-width': 4 }, fr); show(fr, T('next.test') - 0.1, { y: 0 });
  const co = S('g', {}, cv); S('rect', { x: 400, y: 300, width: 160, height: 52, rx: 12, fill: C.blue }, co); for (let k = 0; k < 6; k++) S('line', { x1: 425 + k * 22, y1: 312, x2: 425 + k * 22, y2: 340, stroke: '#fff', 'stroke-width': 3, opacity: .55 }, co); tx(co, 588, 322, 'Test coil', { s: 24, w: 700 }); tx(co, 588, 350, 'one quarter scale', { s: 20, f: C.mute }); show(co, W('next.test', 'coil') - 0.5);
  const ba = S('g', {}, cv); S('line', { x1: 400, y1: 560, x2: 560, y2: 560, stroke: C.ink, 'stroke-width': 6, 'stroke-linecap': 'round' }, ba); S('line', { x1: 480, y1: 560, x2: 480, y2: 630, stroke: C.ink, 'stroke-width': 5 }, ba); S('rect', { x: 350, y: 630, width: 260, height: 130, rx: 16, fill: '#fff', stroke: C.ink, 'stroke-width': 3 }, ba); S('rect', { x: 392, y: 660, width: 176, height: 62, rx: 10, fill: C.ink }, ba);
  const rd = tx(ba, 480, 702, '0.0000 g', { s: 28, w: 700, f: '#fff', a: 'middle' }); tx(ba, 640, 690, 'Precision balance', { s: 24, w: 700 }); tx(ba, 640, 718, 'reads to 0.1 milligram', { s: 20, f: C.mute }); show(ba, W('next.test', 'precision') - 0.4);
  const ob = S('g', {}, cv); S('rect', { x: 462, y: 522, width: 36, height: 36, rx: 9, fill: C.skin, stroke: C.ink, 'stroke-width': 3 }, ob); S('rect', { x: 472, y: 535, width: 16, height: 10, rx: 3, fill: C.ink }, ob); show(ob, W('next.test', 'real') - 0.3, { y: -20 });
  const o = { v: 0 }, up = () => { rd.textContent = o.v.toFixed(4) + ' g'; }; tl.to(o, { v: 0.1, duration: .35, ease: 'power2.out', onUpdate: up }, W('next.test', 'real') + 0.15).to(o, { v: 0.0962, duration: 1.2, ease: 'power1.inOut', onUpdate: up }, W('next.test', 'measured') - 0.2);
  const di = S('g', {}, cv); S('path', { d: 'M440 360 L440 516 M432 372 L440 360 L448 372 M432 504 L440 516 L448 504', stroke: C.red, 'stroke-width': 3, fill: 'none', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, di); tx(di, 588, 430, 'Three distances', { s: 24, w: 700 }); tx(di, 588, 458, '23.2, 25.75 and 28.3 mm', { s: 20, f: C.mute }); show(di, W('next.test', 'three') - 0.3, { y: 0 });
  // right: numbers
  [[940, 'calendar', '4 weeks', 'to run the test', '', W('next.cost', 'four') - 0.3], [1390, 'banknote', 'USD 3,027', 'committed before the result', '8.7% of the budget', W('next.cost', 'three') - 0.3]].forEach(q => { const c = H(d, 'card', { left: q[0] + 'px', top: '225px', width: '420px', height: '250px' }); icon(c, q[1], 30, 26, 42, C.blue); H(c, 'abs num', { left: '30px', top: '80px', fontSize: '66px', lineHeight: '1' }, q[2]); H(c, 'abs lab', { left: '32px', top: '162px', fontSize: '24px' }, q[3]); H(c, 'abs sub', { left: '32px', top: '198px', fontSize: '20px' }, q[4]); show(c, q[5]); });
  const ga = S('g', {}, cv), gx = 940, gw = 870, px = gx + gw * (95.3 - 85) / 20;
  tx(ga, gx, 540, 'Measured force, as a share of the force the model predicts', { s: 24, w: 600 }); S('rect', { x: gx, y: 566, width: gw, height: 44, rx: 22, fill: C.soft }, ga);
  const cpg = S('clipPath', { id: 'cpg' }, cv); S('rect', { x: gx, y: 566, width: gw, height: 44, rx: 22 }, cpg);
  const fill = S('rect', { x: gx, y: 566, width: 0, height: 44, fill: C.green, 'clip-path': 'url(#cpg)' }, ga);
  S('line', { x1: px, y1: 552, x2: px, y2: 624, stroke: C.ink, 'stroke-width': 4, 'stroke-linecap': 'round' }, ga); tx(ga, px, 656, 'pass line: 95.3%', { s: 21, w: 700, a: 'middle' }); tx(ga, gx, 656, '85%', { s: 19, f: C.mute }); tx(ga, gx + gw, 656, '105%', { s: 19, f: C.mute, a: 'end' });
  show(ga, T('next.pass') - 0.2, { y: 0 });
  tl.to(fill, { attr: { width: gw * 15 / 20 }, duration: 1.6, ease: 'power2.out' }, W('next.pass', 'reaches') - 0.2);
  show(tx(cv, gx, 716, 'At or above the line at all three distances: the project goes on', { s: 25, w: 700, f: C.green }), W('next.pass', 'project') - 0.2);
  tl.to(fill, { attr: { width: gw * 6 / 20, fill: C.red }, duration: .8, ease: 'power2.inOut' }, T('next.stop') - 0.1);
  show(tx(cv, gx, 760, 'Below the line: it stops there', { s: 25, w: 700, f: C.red }), T('next.stop') + 0.3);
  closeOverlay(d, { at: T('close') - 0.45, lines: [{ text: 'Proven on paper.', at: T('close') - 0.05 }, { text: 'Not yet in the world.', at: W('close', 'not') - 0.15, color: C.blue }],
    credit: 'Telekinesis think tank run &nbsp;·&nbsp; 8 cells &nbsp;·&nbsp; 42 rounds &nbsp;·&nbsp; 7 gates &nbsp;·&nbsp; all calculated or simulated, nothing built' });
}


finish();
