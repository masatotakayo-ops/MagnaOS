// mkdata.mjs: words.json + facts.json + every line icon -> data.js (SEG, VOICE_END, ICON, FACTS)
import fs from 'node:fs';
const dir = 'node_modules/lucide-static/icons', ICON = {};
for (const f of fs.readdirSync(dir)) if (f.endsWith('.svg')) ICON[f.slice(0, -4)] = fs.readFileSync(`${dir}/${f}`, 'utf8').replace(/<!--[\s\S]*?-->/, '').replace(/\s(width|height)="24"/g, '').replace(/\n\s*/g, ' ').trim();
const W = JSON.parse(fs.readFileSync('words.json')), F = JSON.parse(fs.readFileSync('facts.json')), S = JSON.parse(fs.readFileSync('segs.json'));
F.question = (S.find(s => s.id == 'title.q') || S[0]).say;
fs.writeFileSync('data.js', `const SEG=${JSON.stringify(W.segs)},VOICE_END=${W.voice_end},SILENT=${!!W.silent},FACTS=${JSON.stringify(F)},ICON=${JSON.stringify(ICON)};`);
console.log(Object.keys(ICON).length, 'icons,', W.segs.length, 'sentences,', W.silent ? 'SILENT' : 'voiced');
