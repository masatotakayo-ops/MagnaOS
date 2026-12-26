#!/usr/bin/env python3
"""Gap finder: compare the specification's feature list with a gap matrix (the G1 master) or a
code tree, and print what is covered, partly covered, or missing.

Usage:
  gapfind.py matrix FEATURES.json MATRIX.md [--json OUT]
      MATRIX.md holds a markdown table whose first column is the feature id and which has a
      column named status (covered, partial, missing) and a column named evidence (a path,
      relative to the matrix file, or a URL). Covered rows whose evidence path does not exist
      count as partial.
  gapfind.py code FEATURES.json ROOT [--json OUT]
      Each feature may carry "probe": a list of regular expressions. A feature is covered when
      every probe matches some file under ROOT, partial when some match, missing when none do.
  --roots A,B  extra folders (for example the shared bench clones) that evidence and source paths
      may be relative to; a trailing :line is ignored when checking a path exists.
  --strict  a covered row needs EVERY cited path to resolve, not just one.
  --reuse DIR  a feature marked missing (or partial) with no DIR/<id>.json from reusecheck.py is
      reported as "unsearched": nothing may be called missing until reuse-first looked for it.
Exit code: 0 always; the counts are on the last line as GAPS covered=N partial=N missing=N.
Standard library only.
"""
import json, os, re, sys

def table_rows(md):
    rows, hdr = [], None
    for line in md.splitlines():
        if not line.strip().startswith('|'):
            hdr = None if not rows else hdr; continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if all(set(c) <= set('-: ') for c in cells): continue
        if hdr is None: hdr = [c.lower() for c in cells]; continue
        rows.append(dict(zip(hdr, cells)))
    return rows

ROOTS = []
STRICT = False

def matrix(features, path):
    base = os.path.dirname(os.path.abspath(path))
    rows = {}
    for r in table_rows(open(path, encoding='utf-8').read()):
        k = next(iter(r.values()), '').strip('` ').lower()
        if k: rows[k] = r
    out = []
    for f in features:
        r = rows.get(f['id'].lower())
        if not r: out.append((f, 'missing', 'not in the matrix')); continue
        st = (r.get('status') or '').lower()
        st = 'covered' if 'cover' in st else 'partial' if 'part' in st else 'missing'
        ev = (r.get('evidence') or '').strip('` ')
        src = (r.get('source') or '').strip('` ')
        if st == 'covered':
            paths = [re.sub(r':\d+(-\d+)?$', '', p) for p in re.split(r'[ ,;]+', ev + ' ' + src) if p]
            res_ = [p.startswith('http') or any(os.path.exists(os.path.join(b, p)) for b in [base] + ROOTS) for p in paths]
            ok = all(res_) if STRICT and res_ else any(res_)
            if STRICT and res_ and not all(res_): ev = (ev or '') + ' (' + str(res_.count(False)) + ' cited paths do not resolve)'
            if not ok: st, ev = 'partial', (ev or 'no evidence') + ' (evidence not found)'
        out.append((f, st, ev))
    return out

def code(features, root):
    files = []
    for d, _, fs in os.walk(root):
        if '/.git' in d or '/node_modules' in d: continue
        for n in fs:
            p = os.path.join(d, n)
            try:
                if os.path.getsize(p) < 2_000_000: files.append(p)
            except OSError: pass
    texts = {}
    def hit(rx):
        c = re.compile(rx)
        for p in files:
            if p not in texts:
                try: texts[p] = open(p, encoding='utf-8', errors='ignore').read()
                except OSError: texts[p] = ''
            if c.search(texts[p]): return os.path.relpath(p, root)
        return None
    out = []
    for f in features:
        pr = f.get('probe') or []
        if not pr: out.append((f, 'missing', 'no probe')); continue
        hits = [hit(x) for x in pr]
        n = sum(1 for h in hits if h)
        st = 'covered' if n == len(pr) else 'partial' if n else 'missing'
        out.append((f, st, ', '.join(h for h in hits if h)))
    return out

def main():
    if len(sys.argv) < 4 or sys.argv[1] not in ('matrix', 'code'):
        print(__doc__); return
    global STRICT
    STRICT = '--strict' in sys.argv
    if '--roots' in sys.argv: ROOTS.extend(sys.argv[sys.argv.index('--roots') + 1].split(','))
    features = json.load(open(sys.argv[2], encoding='utf-8'))
    res = matrix(features, sys.argv[3]) if sys.argv[1] == 'matrix' else code(features, sys.argv[3])
    if '--reuse' in sys.argv:
        rd = sys.argv[sys.argv.index('--reuse') + 1]
        res = [(f, ('unsearched' if st in ('missing', 'partial') and ev != 'not in the matrix' and not os.path.exists(os.path.join(rd, f['id'] + '.json')) else st), ev) for f, st, ev in res]
    for f, st, ev in res:
        print(f"{st:8} {f['id']:14} {f['feature'][:70]}" + (f"  [{ev}]" if st != 'covered' else ''))
    c = {k: sum(1 for _, s, _ in res if s == k) for k in ('covered', 'partial', 'missing', 'unsearched')}
    if '--json' in sys.argv:
        json.dump([{'id': f['id'], 'status': s, 'evidence': e} for f, s, e in res],
                  open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
    print(f"GAPS covered={c['covered']} partial={c['partial']} missing={c['missing']}" + (f" unsearched={c['unsearched']}" if '--reuse' in sys.argv else ''))

if __name__ == '__main__':
    main()
