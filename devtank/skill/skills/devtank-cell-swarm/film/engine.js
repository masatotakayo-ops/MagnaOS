// engine.js: the film engine of the Thinktank Cell Swarm explainer.
// Light canvas, diagram-led, 1920x1080. Every cue comes from the narration (data.js: SEG, VOICE_END, ICON, FACTS).
// A story file (story.js) calls the ready scenes below, adds its own scenes for the findings, and ends with finish().
const stage = document.getElementById('stage'), NS = 'http://www.w3.org/2000/svg';
const C = { bg: '#F6F4EF', ink: '#14161A', mute: '#6A6F78', line: '#D9D5CC', blue: '#1E5BFF', green: '#0E9F4F', red: '#E0433F', slate: '#5B6472', sblue: '#E6EDFF', sgreen: '#E2F5EA', sred: '#FBE6E5', soft: '#E9E5DC', skin: '#EDE7DB' };
const tl = gsap.timeline({ paused: true });
const TOTAL = VOICE_END + 3.6, SHOTS = [];
let CLOSE_T = null;
const SI = {}; SEG.forEach((s, i) => { if (s.id) SI[s.id] = i; });
const has = k => typeof k == 'number' ? !!SEG[k] : SI[k] != null;
function seg(k) { const s = typeof k == 'number' ? SEG[k] : SEG[SI[k]]; if (!s) throw new Error('No narration sentence with id "' + k + '" in segs.json'); return s; }
const T = k => seg(k).t0, TE = k => seg(k).t1;
// time at which a word of a sentence is spoken: W('method.round', 'whiteboard'). A missing word falls back to the sentence start.
function W(k, word, nth = 0) { let n = 0; for (const w of seg(k).words) if (w.w.toLowerCase().replace(/[^a-z0-9-]/g, '').startsWith(word)) { if (n++ == nth) return w.t0; } console.warn('cue word not found:', k, word); return seg(k).t0; }

/* ---------- drawing helpers ---------- */
function S(tag, at, par) { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); par && par.appendChild(e); return e; }
function tx(par, x, y, str, o = {}) { const e = S('text', { x, y, 'font-size': o.s || 26, 'font-weight': o.w || 500, fill: o.f || C.ink, 'text-anchor': o.a || 'start', 'letter-spacing': o.ls || 0 }, par); e.textContent = str; if (o.disp) e.style.fontFamily = '"Inter Display",Inter,InterVar,sans-serif'; return e; }
function H(par, cls, css, html) { const e = document.createElement('div'); e.className = cls; Object.assign(e.style, css || {}); e.innerHTML = html || ''; par.appendChild(e); return e; }
// one scene: kicker, headline, visible from t0 to t1 (t1 null = to the end of the film)
function shot(k, head, t0, t1) {
  const d = H(stage, 'shot'), cv = S('svg', { class: 'cv', viewBox: '0 0 1920 1080' }, d);
  if (k) H(d, 'abs kick', {}, k); if (head) H(d, 'abs head', {}, head);
  tl.set(d, { visibility: 'visible' }, Math.max(0, t0 - 0.35)).fromTo(d, { opacity: 0 }, { opacity: 1, duration: .45, ease: 'none' }, Math.max(0, t0 - 0.35));
  if (t1 != null) { tl.to(d, { opacity: 0, duration: .35, ease: 'none' }, t1 - 0.4).set(d, { visibility: 'hidden' }, t1 - 0.04); SHOTS.push(+(t1 - 0.75).toFixed(2)); } else SHOTS.push(+(TOTAL - 0.4).toFixed(2));
  return { d, cv };
}
// An SVG element that scales is scaled about the centre of its own box, given in canvas units (a percentage origin leaves it shifted after the tween).
function show(e, t, o = {}) { const org = {}; if (e instanceof SVGElement) { if (o.sc && o.sc != 1) { const b = e.getBBox(); org.svgOrigin = (b.x + b.width / 2) + ' ' + (b.y + b.height / 2); } } else org.transformOrigin = '50% 50%';
  tl.fromTo(e, Object.assign({ autoAlpha: 0, y: o.y == null ? 18 : o.y, scale: o.sc || 1 }, org), Object.assign({ autoAlpha: 1, y: 0, scale: 1, duration: o.d || .55, ease: o.e || 'power2.out' }, org), t); return e; }
function fade(e, t, d = .4) { tl.fromTo(e, { autoAlpha: 0 }, { autoAlpha: 1, duration: d, ease: 'none' }, t); return e; }
function hide(e, t, d = .3) { tl.to(e, { autoAlpha: 0, duration: d, ease: 'none' }, t); }
function draw(p, t, d = .8) { p.setAttribute('pathLength', 1); p.style.strokeDasharray = 1; tl.fromTo(p, { strokeDashoffset: 1, autoAlpha: 0 }, { strokeDashoffset: 0, autoAlpha: 1, duration: d, ease: 'power2.inOut' }, t); return p; }
// counts a number up from 0. hid = keep the element hidden until the count starts
function count(e, to, t, d = 1.2, fmt = v => Math.round(v).toLocaleString('en-US'), hid) { const o = { v: 0 }; e.textContent = fmt(0); if (hid) tl.fromTo(e, { autoAlpha: 0 }, { autoAlpha: 1, duration: .2, ease: 'none' }, t); tl.to(o, { v: to, duration: d, ease: 'power2.out', onUpdate: () => { e.textContent = fmt(o.v); } }, t); }
function icon(par, name, x, y, sz, col) { if (!ICON[name]) console.warn('no icon named', name); return H(par, 'ic', { left: x + 'px', top: y + 'px', width: sz + 'px', height: sz + 'px', color: col || C.ink }, ICON[name] || ''); }
function arrow(par, x1, y1, x2, y2, col = C.ink, wd = 3) { const g = S('g', {}, par), a = Math.atan2(y2 - y1, x2 - x1), L = 14; S('line', { x1, y1, x2, y2, stroke: col, 'stroke-width': wd, 'stroke-linecap': 'round' }, g); S('path', { d: `M${x2} ${y2} L${x2 - L * Math.cos(a - .45)} ${y2 - L * Math.sin(a - .45)} M${x2} ${y2} L${x2 - L * Math.cos(a + .45)} ${y2 - L * Math.sin(a + .45)}`, stroke: col, 'stroke-width': wd, 'stroke-linecap': 'round', fill: 'none' }, g); return g; }
function cell(par, x, y, n, r = 46) { const g = S('g', {}, par); const c = S('circle', { cx: x, cy: y, r, fill: '#fff', stroke: C.ink, 'stroke-width': r > 30 ? 3 : 2.5 }, g); const t = tx(g, x, y + r * 0.24, String(n), { s: Math.round(r * 0.65), w: 700, a: 'middle' }); return { g, c, t, x, y, r }; }
function card(par) { const g = S('g', {}, par); S('rect', { x: 0, y: 0, width: 64, height: 44, rx: 8, fill: '#fff', stroke: C.ink, 'stroke-width': 2.5 }, g); S('rect', { x: 11, y: 12, width: 42, height: 6, rx: 3, fill: C.blue }, g); S('rect', { x: 11, y: 25, width: 28, height: 6, rx: 3, fill: C.line }, g); return g; }
function badge(par, x, y, ok) { const g = S('g', {}, par); S('circle', { cx: x, cy: y, r: 17, fill: ok ? C.green : C.red }, g); S('path', { d: ok ? `M${x - 8} ${y} l5.5 6 l10 -11` : `M${x - 6} ${y - 6} l12 12 M${x + 6} ${y - 6} l-12 12`, stroke: '#fff', 'stroke-width': 3.5, fill: 'none', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, g); return g; }
function wrapLines(s, n) { const words = s.split(' '), target = Math.ceil(s.length / n) + 2, out = ['']; for (const w of words) { if (out[out.length - 1].length + w.length + 1 > target && out[out.length - 1] && out.length < n) out.push(''); out[out.length - 1] += (out[out.length - 1] ? ' ' : '') + w; } return out; }

/* ---------- ready scene 1: the question ---------- */
// sentences: title.q, title.setup, title.plan. o.art(d, cv, t1) draws the picture on the right (x 1150 to 1820); default: the cells around a question mark.
function sceneTitle(o = {}) {
  const t1 = T(o.next || 'method.same') - 0.1, { d, cv } = shot(null, null, 0, t1);
  const q = FACTS.question, lines = wrapLines(q, q.length <= 16 ? 1 : q.length <= 40 ? 2 : 3), mx = Math.max(...lines.map(l => l.length)), fs = Math.round(Math.max(60, Math.min(124, 2000 / mx)));
  const top = 250, chips = top + lines.length * fs * 1.02 + 86;
  show(H(d, 'abs kick', { top: (top - 60) + 'px' }, (FACTS.title || 'Idea') + ' &nbsp;·&nbsp; think tank run'), 0.1);
  show(H(d, 'abs hero', { left: '106px', top: top + 'px', fontSize: fs + 'px' }, lines.join('<br>')), 0.2, { d: .8 });
  const row = H(d, 'abs', { left: '110px', top: chips + 'px', display: 'flex', gap: '36px' });
  show(H(row, 'chip', { position: 'static' }, FACTS.cells + ' identical AI cells'), W('title.setup', 'identical') - 0.5);
  show(H(row, 'chip', { position: 'static' }, FACTS.rounds + ' rounds'), W('title.setup', 'rounds') - 0.7);
  if (has('title.plan')) {                           // the sentence that announces the two parts may be left out of a long script
    show(H(d, 'abs lab', { left: '112px', top: (chips + 130) + 'px', fontSize: '34px' }, '<span style="color:#1E5BFF;font-weight:800">1</span> &nbsp; How the experiment worked'), W('title.plan', 'how') - 0.2);
    show(H(d, 'abs lab', { left: '112px', top: (chips + 190) + 'px', fontSize: '34px' }, '<span style="color:#1E5BFF;font-weight:800">2</span> &nbsp; What it found'), W('title.plan', 'what') - 0.2);
  }
  if (o.art) return o.art(d, cv, t1);
  const cx = 1500, cy = 480, n = FACTS.cells, g = S('g', {}, cv); fade(g, 0.5, .7);
  S('circle', { cx, cy, r: 96, fill: '#fff', stroke: C.ink, 'stroke-width': 4 }, g); tx(g, cx, cy + 34, '?', { s: 100, w: 800, f: C.blue, a: 'middle', disp: 1 });
  for (let k = 0; k < n; k++) { const a = (k / n) * 2 * Math.PI - Math.PI / 2, p = S('circle', { cx: cx + 220 * Math.cos(a), cy: cy + 220 * Math.sin(a), r: n > 12 ? 14 : 20, fill: '#fff', stroke: C.ink, 'stroke-width': 3 }, g);
    for (let t = 1.2 + k * 0.22; t < t1 - 1.5; t += Math.max(2.4, n * 0.22)) tl.to(p, { attr: { fill: C.blue, stroke: C.blue }, duration: .25 }, t).to(p, { attr: { fill: '#fff', stroke: C.ink }, duration: .6 }, t + .45); }
}

/* ---------- ready scene 2: how a round works ---------- */
// sentences: method.same, method.round, method.referee, method.kept, method.out, method.count, method.keptn
function sceneMethod(o = {}) {
  const N = FACTS.cells, R = N <= 8 ? 46 : N <= 12 ? 38 : N <= 16 ? 32 : 26;
  const { d, cv } = shot(o.kick || '01 &nbsp;·&nbsp; How the experiment worked', FACTS.cellsWord + ' identical cells, one shared whiteboard', T('method.same'), T('roles.nobody') - 0.1);
  show(H(d, 'abs sub', { left: '110px', top: '171px', fontSize: '28px' }, 'Every cell starts from the same instructions'), W('method.same', 'same') - 0.2);
  const cells = []; for (let k = 0; k < N; k++) { const a = (k * 360 / N + 180 / N) * Math.PI / 180; const c = cell(cv, 640 + 420 * Math.cos(a), 505 + 236 * Math.sin(a), k + 1, R); cells.push(c); show(c.g, T('method.same') + 0.1 + k * Math.min(0.13, 1.1 / N), { y: 0, sc: .6, d: .4, e: 'back.out(1.6)' }); }
  const wb = S('g', {}, cv); S('rect', { x: 480, y: 410, width: 320, height: 190, rx: 14, fill: '#fff', stroke: C.ink, 'stroke-width': 3 }, wb); tx(wb, 640, 448, 'Shared whiteboard', { s: 27, w: 700, a: 'middle' }); show(wb, T('method.round') - 0.2);
  const rows = [0, 1, 2, 3].map(k => S('rect', { x: 530, y: 466 + k * 29, width: [220, 170, 200, 150][k], height: 13, rx: 6.5, fill: k == 3 ? C.green : C.soft, opacity: 0 }, cv));
  function fly(from, to, t, dur = .9) { const g = card(cv); tl.fromTo(g, { x: from[0] - 32, y: from[1] - 22, autoAlpha: 0 }, { autoAlpha: 1, duration: .18, ease: 'none' }, t).to(g, { x: to[0] - 32, y: to[1] - 22, duration: dur, ease: 'power2.inOut' }, t + .15); return g; }
  [[Math.floor(N * 5 / 8), W('method.round', 'calculation') - 0.2], [Math.floor(N / 8), W('method.round', 'simulation') - 0.2], [Math.floor(N * 3 / 8), W('method.round', 'wrote') - 0.1]].forEach(([k, t], j) => {
    const c = cells[k]; tl.to(c.g, { scale: 1.14, duration: .18, yoyo: true, repeat: 1, svgOrigin: c.x + ' ' + c.y, ease: 'sine.inOut' }, t - .1).to(c.c, { attr: { stroke: C.blue }, duration: .2 }, t - .1).to(c.c, { attr: { stroke: C.ink }, duration: .4 }, t + 1.2);
    const g = fly([c.x, c.y], [640, 500], t); hide(g, t + 1.0, .2); tl.to(rows[j], { opacity: 1, duration: .25 }, t + 1.0);
  });
  const rf = S('g', {}, cv); S('rect', { x: 1290, y: 400, width: 300, height: 210, rx: 22, fill: '#fff', stroke: C.ink, 'stroke-width': 3 }, rf); tx(rf, 1440, 540, 'Referee', { s: 32, w: 700, a: 'middle' }); tx(rf, 1440, 580, 'runs the work again', { s: 27, f: C.mute, a: 'middle' });
  const tR = W('method.referee', 'referee') - 0.3; show(rf, tR); show(icon(d, 'clipboard-check', 1408, 424, 64, C.blue), tR);
  fade(S('line', { x1: 796, y1: 505, x2: 1274, y2: 505, stroke: C.line, 'stroke-width': 4, 'stroke-dasharray': '2 13', 'stroke-linecap': 'round' }, cv), tR, .6);
  const t1 = W('method.referee', 'ran') - 0.6, k1 = fly([760, 505], [1232, 505], t1, 1.0);
  const tk = W('method.kept', 'stayed') - 0.9, b1 = badge(cv, 1262, 478, true); show(b1, tk, { y: 0, sc: .4, d: .3, e: 'back.out(2)' });
  tl.to(k1, { x: 640 - 32, y: 500 - 22, duration: .9, ease: 'power2.inOut' }, tk + .45).to(b1, { x: 640 - 1232, y: -5, duration: .9, ease: 'power2.inOut' }, tk + .45); hide(k1, tk + 1.35, .2); hide(b1, tk + 1.35, .2);
  tl.to(rows[3], { opacity: 1, duration: .25 }, tk + 1.35); show(tx(cv, 640, 648, 'Same numbers, something new: kept', { s: 28, w: 700, f: C.green, a: 'middle' }), tk + 1.35);
  const t2 = T('method.out') - 0.9, k2 = fly([760, 505], [1232, 505], t2, .8);
  const tx2 = W('method.out', 'thrown') - 0.25, b2 = badge(cv, 1262, 478, false); show(b2, tx2, { y: 0, sc: .4, d: .3, e: 'back.out(2)' });
  show(icon(d, 'trash-2', 1662, 462, 84, C.mute), T('method.out') - 0.3); show(tx(cv, 1704, 594, 'Thrown out', { s: 28, w: 700, f: C.red, a: 'middle' }), T('method.out') - 0.3);
  tl.to(k2, { x: 1704 - 32, y: 440, duration: .7, ease: 'power2.in' }, tx2 + .4).to(b2, { x: 1704 - 1232, y: -43, duration: .7, ease: 'power2.in' }, tx2 + .4); hide(k2, tx2 + .95, .2); hide(b2, tx2 + .95, .2);
  const tc = T('method.keptn'), av = Math.max(1.2, T('roles.nobody') - 0.6 - tc);       // the four counts share the time the last sentence leaves
  [[300, FACTS.submitted, 'pieces of work submitted', C.ink, W('method.count', 'submitted') + 0.2, 1.4], [740, FACTS.kept, 'kept', C.green, tc, Math.min(1.2, av * 0.45)], [1180, FACTS.rejected, 'rejected by referees', C.red, o.rejectedAt != null ? o.rejectedAt : tc + av * 0.36, Math.min(.8, av * 0.3)], [1620, FACTS.replaced, o.replacedLabel || 'later replaced', C.mute, o.replacedAt != null ? o.replacedAt : tc + av * 0.52, Math.min(.8, av * 0.3)]].filter(q => q[1] != null).forEach(([x, n, lab, col, t, dur], k, all) => { if (all.length == 3) x = [400, 960, 1520][k];
    const g = S('g', {}, cv); const num = tx(g, x, 878, '0', { s: 80, w: 800, f: col, a: 'middle', disp: 1 }); tx(g, x, 924, lab, { s: 28, f: C.mute, a: 'middle' }); show(g, t - .1); count(num, n, t, dur);
  });
}

/* ---------- ready scene 3: how the cells specialised ---------- */
// sentences: roles.nobody, roles.drift, roles.end
function sceneRoles(o = {}) {
  const N = FACTS.cells, R = N <= 8 ? 46 : N <= 12 ? 38 : N <= 16 ? 30 : 22, sp = 2 * R + 18, per = N <= 12 ? 3 : 4;
  const { d, cv } = shot(o.kick || '02 &nbsp;·&nbsp; How the cells specialised', 'Nobody assigned the jobs', T('roles.nobody'), T('gates.seven') - 0.1);
  const order = ['EXP', 'MICRO', 'THEO', 'PRED'].filter(r => (FACTS.roles[r] || []).length), col = { EXP: C.blue, MICRO: C.green, THEO: C.ink, PRED: C.slate }, cxs = { EXP: 350, MICRO: 800, THEO: 1250, PRED: 1680 }; if (order.length == 3) order.forEach((r, k) => { cxs[r] = [440, 960, 1480][k]; });
  const name = { EXP: ['Experimenters', 'run the tests', 'experimenter', 1.1], MICRO: ['Probe-makers', 'look for weak points', 'probe', 1.0], THEO: ['Theorists', 'write the theory', 'theory', 0.9], PRED: ['Forecasters', 'make and score predictions', 'forecast', 0.7] };
  const where = {}, maxRows = Math.max(1, ...order.map(r => Math.ceil((FACTS.roles[r] || []).length / per)));
  order.forEach(r => (FACTS.roles[r] || []).forEach((n, j, a) => { const row = Math.floor(j / per), inRow = Math.min(per, a.length - row * per), k = j - row * per; where[n] = [r, cxs[r] + (k - (inRow - 1) / 2) * sp, 430 + row * sp]; }));
  const tEnd = T('roles.end'), tR = {}; order.forEach(r => { tR[r] = (FACTS.roles[r] || []).length ? Math.max(tEnd + 0.1, W('roles.end', name[r][2]) - name[r][3]) : TE('roles.end') - 0.8; });
  for (let k = 0; k < N; k++) {
    const c = cell(cv, 320 + k * (1280 / Math.max(1, N - 1)), 300, k + 1, R); show(c.g, T('roles.nobody') + k * Math.min(0.07, 0.6 / N), { y: 0, sc: .6, d: .35, e: 'back.out(1.6)' });
    const w = where[k + 1]; if (!w) { tl.to(c.g, { autoAlpha: .35, duration: .4 }, tEnd); continue; }
    tl.to(c.g, { x: w[1] - c.x, y: w[2] - c.y, duration: 1.9, ease: 'power2.inOut' }, T('roles.drift') + 0.15 + k * Math.min(0.09, 0.8 / N));
    tl.to(c.c, { attr: { fill: col[w[0]], stroke: col[w[0]] }, duration: .35 }, tR[w[0]]).to(c.t, { attr: { fill: '#fff' }, duration: .35 }, tR[w[0]]);
  }
  const ly = 430 + (maxRows - 1) * sp + R + 114;
  order.forEach(r => { const n = (FACTS.roles[r] || []).length, x = cxs[r], g = S('g', {}, cv);
    tx(g, x, ly, String(n), { s: 92, w: 800, f: n ? col[r] : C.mute, a: 'middle', disp: 1 }); tx(g, x, ly + 50, n == 1 ? name[r][0].replace(/s$/, '') : name[r][0], { s: 32, w: 700, a: 'middle', f: n ? C.ink : C.mute }); tx(g, x, ly + 90, n == 1 ? name[r][1].replace(/^(\w+)/, '$1s') : n ? name[r][1] : 'no cell took this role', { s: 28, f: C.mute, a: 'middle' }); show(g, tR[r] + 0.1);
    if (!n) fade(S('circle', { cx: x, cy: 430, r: R, fill: 'none', stroke: C.mute, 'stroke-width': 3, 'stroke-dasharray': '7 9' }, cv), tR[r]); });
  const p = FACTS.probe, ng = S('g', {}, cv), ny = Math.min(860, ly + 176);
  tx(ng, 960, ny, 'Each cell drifted toward the work it kept winning at.', { s: 28, f: C.mute, a: 'middle' }); if (p) tx(ng, 960, ny + 40, 'A cell’s speciality could be read from its private notes alone for ' + p.hit + ' of ' + p.n + ' cells.', { s: 28, f: C.mute, a: 'middle' });
  show(ng, TE('roles.end') - 1.6);
}

/* ---------- ready scene 4: the seven gates ---------- */
// sentences: gates.seven, gates.names, gates.exam, gates.fail (only if a gate failed a first try), gates.retry (only if it then passed), gates.end
function sceneGates(o) {
  const { d, cv } = shot(o.kick || '03 &nbsp;·&nbsp; The seven gates', 'Seven gates, each closed by an unseen exam', T('gates.seven'), T(o.next) - 0.1);
  const D = [['Ground', 'what is', 'known', 'ground'], ['Model', 'can be', 'proved wrong', 'model'], ['Proof', 'tested on', 'new cases', 'proof'], ['Design', 'a complete', 'design', 'design'], ['Build', 'built as far', 'as possible', 'build'], ['Harden', 'safety, cost,', 'failures', 'hardening'], ['Production', 'production', 'package', 'production']];
  draw(S('line', { x1: 109, y1: 600, x2: 1811, y2: 600, stroke: C.line, 'stroke-width': 4, 'stroke-linecap': 'round' }, cv), T('gates.seven') + 0.1, 1.2);
  const tEnd = T('gates.end'); let late = 0;
  D.forEach((q, k) => {
    const G = FACTS.gates[k] || { tries: [], state: 'open' }, tries = G.tries || [], last = tries[tries.length - 1], first = tries[0];
    const x = 109 + k * 248, cx = x + 107, g = S('g', {}, cv);
    const r = S('rect', { x, y: 290, width: 214, height: 250, rx: 18, fill: '#fff', stroke: C.line, 'stroke-width': 3 }, g);
    tx(g, x + 22, 362, String(k + 1), { s: 58, w: 800, f: C.blue, disp: 1 }); tx(g, x + 22, 414, q[0], { s: 28, w: 700 }); tx(g, x + 22, 462, q[1], { s: 26, f: C.mute }); tx(g, x + 22, 498, q[2], { s: 26, f: C.mute });
    S('line', { x1: cx, y1: 540, x2: cx, y2: 600, stroke: C.line, 'stroke-width': 4 }, g); S('circle', { cx, cy: 600, r: 9, fill: C.line }, g);
    show(g, W('gates.names', q[3]) - 0.2);
    if (!last) return;
    const str = t => t.passed + ' of ' + t.total, tS = W('gates.exam', 'exam') - 0.1 + k * 0.14, retried = tries.length > 1 && !first.ok;
    if (tries.length > 2) {                          // three or more exams at one gate: every score is shown, in a panel under the gate row
      const n = tries.length, k0 = Math.max(0, Math.min(k, 7 - n)), px = 109 + k0 * 248, pw = (n - 1) * 248 + 214, lab = o.tryLabels || tries.map((t, j) => 'exam ' + (j + 1));
      const pg = S('g', {}, cv); S('rect', { x: px, y: 632, width: pw, height: 168, rx: 18, fill: '#fff', stroke: C.line, 'stroke-width': 3 }, pg); S('line', { x1: cx, y1: 609, x2: cx, y2: 632, stroke: C.line, 'stroke-width': 4 }, pg);
      tx(pg, px + 22, 674, o.tryHead || 'Exams at gate ' + (k + 1), { s: 26, w: 700, f: C.mute }); show(pg, tS);
      tries.forEach((t, j) => { const tj = o.tryAt && o.tryAt[j] != null ? o.tryAt[j] : tS + 0.4 + j * 0.7, g2 = S('g', {}, cv), col = t.ok ? C.green : C.red;
        tx(g2, px + 22 + j * 248, 734, str(t), { s: 44, w: 800, f: col, disp: 1 }); tx(g2, px + 22 + j * 248, 774, lab[j], { s: 26, w: 600, f: col }); show(g2, tj);
        if (j == n - 1) tl.to(r, { attr: { stroke: col }, duration: .3 }, tj); });
      if (last.ok) { const tA = tEnd + 0.15; show(badge(cv, x + 180, 324, true), tA, { y: 0, sc: .4, d: .3, e: 'back.out(2)' }); }
      if (G.state == 'killed' && k < 6 && k0 + n < 7) { const nx = 109 + (k0 + n) * 248, nw = (6 - k0 - n) * 248 + 214; show(tx(cv, nx + nw / 2, 728, (k < 5 ? 'Gates ' + (k + 2) + ' to 7 were' : 'Gate 7 was') + ' not reached', { s: 28, f: C.mute, a: 'middle' }), tEnd + 0.3); }
      return;
    }
    if (!retried) { show(tx(cv, cx, 668, str(last), { s: 34, w: 800, f: last.ok ? C.green : C.red, a: 'middle' }), tS); if (!last.ok) { show(tx(cv, cx, 706, G.state == 'killed' ? 'stopped here' : 'not passed yet', { s: 26, w: 600, f: C.red, a: 'middle' }), tS); tl.to(r, { attr: { stroke: C.red }, duration: .3 }, tS); } }
    else {
      const f = tx(cv, cx, 668, str(first), { s: 34, w: 800, f: C.red, a: 'middle' }), fl = tx(cv, cx, 704, 'failed first try', { s: 26, w: 600, f: C.red, a: 'middle' });
      const tF = (has('gates.fail') ? T('gates.fail') : tS) + 0.1 + late * 0.4; show(f, tF); show(fl, tF); tl.to(r, { attr: { stroke: C.red }, duration: .3 }, tF);
      const tP = (has('gates.retry') ? W('gates.retry', 'passed') - 0.2 : tF + 1.5) + late * 0.35; late++;
      tl.to(f, { y: 84, scale: .8, opacity: .75, duration: .45, transformOrigin: '50% 50%', ease: 'power2.inOut' }, tP).to(fl, { autoAlpha: 0, duration: .2 }, tP);
      show(tx(cv, cx, 668, str(last), { s: 34, w: 800, f: last.ok ? C.green : C.red, a: 'middle' }), tP + .25); show(tx(cv, cx, 706, tries.length == 2 ? 'second try' : 'try ' + tries.length, { s: 26, w: 600, f: last.ok ? C.green : C.red, a: 'middle' }), tP + .25);
      tl.to(r, { attr: { stroke: last.ok ? C.green : C.red }, duration: .3 }, tP + .25);
    }
    if (last.ok) { const tA = tEnd + 0.15 + k * 0.1; tl.to(r, { attr: { stroke: C.green }, duration: .3 }, tA); show(badge(cv, x + 180, 324, true), tA, { y: 0, sc: .4, d: .3, e: 'back.out(2)' }); }
  });
  const nPass = FACTS.gates.filter(g => g.state == 'passed').length, out = FACTS.outcome;
  const line = out == 'passed' ? ['All seven gates passed', C.green, 'No stop condition was met at any gate'] : out == 'killed' ? ['The run stopped at gate ' + (nPass + 1), C.red, 'A stop condition set at the start was met'] : out == 'closed' ? ['The run was closed at gate ' + (nPass + 1), C.ink, FACTS.closedWhy || 'Closed by decision, before the exam of this gate'] : [nPass + ' of 7 gates passed so far', C.ink, 'The run is still open'];
  show(tx(cv, 960, 868, o.endLine || line[0], { s: 50, w: 800, f: line[1], a: 'middle', disp: 1 }), tEnd + 0.5); show(tx(cv, 960, 916, o.endSub || line[2], { s: 28, f: C.mute, a: 'middle' }), tEnd + 1.2);
}

/* ---------- templates for the findings ---------- */
// up to six number cards. cards: [{icon, num, label, sub, at, late: {html, at}}]  (label up to 30 characters, sub up to 36)
function sceneStats(o) {
  const { d, cv } = shot(o.kick, o.head, o.t0, o.t1), X = [110, 690, 1270], Y = [225, 565];
  o.cards.forEach((q, k) => { const c = H(d, 'card', { left: X[k % 3] + 'px', top: Y[k / 3 | 0] + 'px', width: '540px', height: '300px' });
    icon(c, q.icon, 34, 30, 46, C.blue); H(c, 'abs num', { left: '34px', top: '84px', fontSize: (q.num.length > 12 ? 46 : q.num.length > 9 ? 60 : q.num.length > 6 ? 76 : 96) + 'px', lineHeight: '1' }, q.num);
    H(c, 'abs lab', { left: '36px', top: '200px' }, q.label); const s = H(c, 'abs sub', { left: '36px', top: '242px' }, (q.sub || '') + (q.late ? '<span class="late">' + q.late.html + '</span>' : ''));
    show(c, q.at - 0.15); if (q.late) tl.fromTo(s.querySelector('.late'), { opacity: 0 }, { opacity: 1, duration: .3 }, q.late.at); });
  return { d, cv };
}
// up to four wide rows, for example the catches. rows: [{icon, title, sub, at}], tone 'red' or 'blue', foot: {text, at}
function sceneRows(o) {
  const { d, cv } = shot(o.kick, o.head, o.t0, o.t1), n = o.rows.length, h = n > 3 ? 150 : 170, step = n > 3 ? 168 : 195, col = o.tone == 'blue' ? C.blue : C.red, bg = o.tone == 'blue' ? C.sblue : C.sred;
  o.rows.forEach((q, k) => { const c = H(d, 'card', { left: '110px', top: (225 + k * step) + 'px', width: '1700px', height: h + 'px' });
    H(c, 'abs', { left: '34px', top: (h - 98) / 2 + 'px', width: '98px', height: '98px', borderRadius: '50%', background: bg }); icon(c, q.icon, 58, (h - 98) / 2 + 24, 50, col);
    H(c, 'abs', { left: '166px', top: (h / 2 - 51) + 'px', fontSize: '40px', fontWeight: 700, letterSpacing: '-0.5px' }, q.title); H(c, 'abs', { left: '166px', top: (h / 2 + 11) + 'px', fontSize: '26px', color: C.mute }, q.sub || ''); show(c, q.at - 0.15); });
  if (o.foot) show(H(d, 'abs sub', { left: '112px', top: (225 + n * step + 20) + 'px', fontSize: '26px' }, o.foot.text), o.foot.at);
  return { d, cv };
}
// the closing card, laid over the last scene. lines: [{text, at, color}], credit: small line under them
function closeOverlay(d, o) {
  CLOSE_T = o.at; const ov = H(d, 'abs', { left: 0, top: 0, width: '1920px', height: '1080px', background: C.bg });
  tl.fromTo(ov, { autoAlpha: 0 }, { autoAlpha: 1, duration: .5, ease: 'none' }, o.at); SHOTS.push(+(o.at - 0.2).toFixed(2));
  const mx = Math.max(...o.lines.map(l => l.text.length)), fs = Math.round(Math.max(64, Math.min(132, 2700 / mx)));
  o.lines.forEach((l, k) => show(H(ov, 'abs hero', { left: '106px', top: (330 + k * fs * 1.14) + 'px', fontSize: fs + 'px', color: l.color || C.ink }, l.text), l.at, { d: .7 }));
  if (o.credit) show(H(ov, 'abs sub', { left: '112px', top: (330 + o.lines.length * fs * 1.14 + 70) + 'px', fontSize: '26px' }, o.credit), VOICE_END + 0.3);
}

/* ---------- captions, progress line, ready flag: call last ---------- */
function finish() {
  const cap = H(stage, '', {}); cap.id = 'cap';
  SEG.forEach((s, si) => {
    const cl = []; let cur = [];                     // clauses end at punctuation; merge clauses up to 64 characters, split longer ones near the middle
    for (const w of s.words) { cur.push(w); if (/[,.?!:]$/.test(w.w)) { cl.push(cur); cur = []; } } if (cur.length) cl.push(cur);
    const len = a => a.reduce((n, w) => n + w.w.length + 1, 0), ch = [];
    for (let c of cl) { while (len(c) > 64) { let k = 1, best = 1, half = len(c) / 2; for (let n = 0; k < c.length; k++) { n += c[k - 1].w.length + 1; if (Math.abs(n - half) < Math.abs(len(c.slice(0, best)) - half)) best = k; } while (best > 1 && /^(a|an|the|at|of|to|is|in|on|and|for|or|by|its)$/i.test(c[best - 1].w)) best--; ch.push(c.slice(0, best)); c = c.slice(best); }
      if (ch.length && len(ch[ch.length - 1]) + len(c) <= 64 && c !== cl[0]) ch[ch.length - 1] = ch[ch.length - 1].concat(c); else ch.push(c); }
    ch.forEach((c, k) => { const e = H(cap, '', {}, (typeof CAPFIX == 'undefined' ? [] : CAPFIX).reduce((a, f) => a.replace(f[0], f[1]), c.map(w => w.w).join(' '))); const t0 = c[0].t0 - 0.06, t1 = k < ch.length - 1 ? ch[k + 1][0].t0 - 0.08 : Math.min(s.t1 + 0.3, si < SEG.length - 1 ? SEG[si + 1].t0 - 0.1 : s.t1 + 0.3);
      tl.set(e, { visibility: 'visible' }, t0).fromTo(e, { opacity: 0 }, { opacity: 1, duration: .12, ease: 'none' }, t0).to(e, { opacity: 0, duration: .1, ease: 'none' }, t1 - .1).set(e, { visibility: 'hidden' }, t1); });
  });
  if (CLOSE_T != null) tl.to(cap, { autoAlpha: 0, duration: .3 }, CLOSE_T);
  const pr = H(stage, '', {}, '<i></i>'); pr.id = 'prog'; tl.to('#prog i', { scaleX: 1, duration: TOTAL, ease: 'none' }, 0);
  tl.to({}, { duration: 0.01 }, TOTAL - 0.01);
  window.TOTAL = TOTAL; window.SHOTS = SHOTS; window.seekTo = t => { tl.time(Math.min(t, TOTAL - 0.001)); };
  Promise.all(['500 20px Inter', '700 20px Inter', '800 20px Inter', '700 20px InterVar', '800 20px "Inter Display"'].map(f => document.fonts.load(f).catch(() => 0))).then(() => document.fonts.ready).then(() => { tl.time(0); window.READY = true; });
}
window.addEventListener('error', e => { window.FILM_ERROR = String(e.message); });
