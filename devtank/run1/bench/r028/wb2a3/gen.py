"""gen.py: ar/*.txt (index|arabic, '=' keeps an identifier) + keys.json, and ar/more.tsv (english<TAB>arabic)
-> tree/aurora_slice/arabic_work.js and keep.json."""
import json, glob, os
keys = json.load(open('keys.json')); D = {}; keep = set()
for f in sorted(glob.glob('ar/t*.txt')):
    for line in open(f, encoding='utf-8'):
        i, ar = line.rstrip('\n').split('|', 1); en = keys[int(i)]
        if ar == '=': keep.add(en)
        else: D[en] = ar
for f in sorted(glob.glob('ar/more*.tsv')):
    for line in open(f, encoding='utf-8'):
        if '\t' not in line: continue
        en, ar = line.rstrip('\n').split('\t', 1)
        if ar == '=': keep.add(en)
        else: D[en] = ar
json.dump(sorted(keep), open('keep.json', 'w'), ensure_ascii=False, indent=0)
TYPED = [keys[75], 'Northwind Cycles', '17 Dec', 'Replied']
D.setdefault('17 Dec', '17 ديسمبر')
head = open('patterns.js', encoding='utf-8').read()
open('tree/aurora_slice/arabic_work.js', 'w', encoding='utf-8').write(
    "/* Arabic for the Workforce wall, Workers, Teach, Workflows, Evolve, and the Autonomy, Budgets, and Safety settings.\n"
    "   Read by arabic.js: exact strings first, then the sentence shapes below. The mockup's sample text is translated\n"
    "   too; identifiers (addresses, model names, file names) stay as they are. */\n"
    "window.AURORA_AR_WORK={D:" + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ",\ntypedBox:'xwtt',\nvalues:" + json.dumps({k: D[k] for k in ['22:00 to 07:00','Codex 1, Reviewer 1, and Vision 1','Docs 1, Reviewer 2, and Forecast','Docs 2 and Scout']}, ensure_ascii=False) + ",\n"
    + "typedText:s=>{ const v=s.trim(); if(!v) return null; for(const en of " + json.dumps(TYPED) + "){ if(en.startsWith(v)){ const ar=window.AURORA_AR_WORK.D[en]; if(ar) return s.replace(v,()=>ar.slice(0,Math.max(1,Math.round(ar.length*v.length/en.length)))); } } return null; },\n"
    + head + "};\n")
print(len(D), 'entries', len(keep), 'kept')
