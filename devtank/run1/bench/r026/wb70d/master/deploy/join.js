// node join.js <signal url> <ms to stay>: a real WebRTC join from headless Chromium. Prints [state, frames].
// LiveKit speaks JSON once the client sends a text frame; frames sent before that are protobuf.
const { chromium } = require('playwright');
const join = async ([url, wait]) => {
  const pc = new RTCPeerConnection(), seen = [];
  const ws = new WebSocket(url); ws.binaryType = 'arraybuffer';
  const fields = b => { let i = 0; const out = [];
    const num = () => { let v = 0, s = 0, x; do { x = b[i++]; v += (x & 127) * 2 ** s; s += 7 } while (x & 128); return v };
    while (i < b.length) { const t = num(), f = t >>> 3, w = t & 7;
      if (w === 0) out.push([f, num()]); else if (w === 2) { const n = num(); out.push([f, b.subarray(i, i + n)]); i += n }
      else i += w === 5 ? 4 : 8 }
    return out };
  const text = b => new TextDecoder().decode(b);
  const get = (b, n) => (fields(b).find(x => x[0] === n) || [])[1];
  let ready = Promise.resolve();
  const offer = async (sdp, id) => { await pc.setRemoteDescription({type: 'offer', sdp});
    await pc.setLocalDescription(await pc.createAnswer());
    ws.send(JSON.stringify({answer: {type: 'answer', sdp: pc.localDescription.sdp, id}})) };
  const trickle = c => ready = ready.then(() => pc.addIceCandidate(JSON.parse(c)));
  pc.onicecandidate = e => e.candidate && ws.send(JSON.stringify(
    {trickle: {candidateInit: JSON.stringify(e.candidate), target: 'SUBSCRIBER'}}));
  ws.onmessage = m => {
    if (typeof m.data === 'string') { const r = JSON.parse(m.data); seen.push(Object.keys(r)[0]);
      if (r.offer) ready = ready.then(() => offer(r.offer.sdp, r.offer.id));
      if (r.trickle && r.trickle.target !== 'PUBLISHER') trickle(r.trickle.candidateInit); }
    else for (const [f, v] of fields(new Uint8Array(m.data))) { seen.push('pb' + f);
      if (f === 3) ready = ready.then(() => offer(text(get(v, 2)), get(v, 3) || 0));
      if (f === 4 && !get(v, 2)) trickle(text(get(v, 1))); } };
  await new Promise((ok, no) => { ws.onopen = ok; ws.onerror = () => no(new Error('socket refused')) });
  ws.send(JSON.stringify({ping: '1'}));
  const beat = setInterval(() => ws.send(JSON.stringify({ping: '1'})), 2000);
  for (let n = 0; n < 100 && pc.connectionState !== 'connected'; n++) await new Promise(r => setTimeout(r, 100));
  await new Promise(r => setTimeout(r, wait));
  const state = pc.connectionState;
  clearInterval(beat); ws.send(JSON.stringify({leave: {reason: 'CLIENT_INITIATED'}})); ws.close(); pc.close();
  return [state, seen.slice(0, 8)] };
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  console.log(JSON.stringify(await page.evaluate(join, [process.argv[2], Number(process.argv[3])])));
  await browser.close();
})().catch(e => { console.error(e.message); process.exit(1) });
