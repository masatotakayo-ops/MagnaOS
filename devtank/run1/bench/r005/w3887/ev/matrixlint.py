#!/usr/bin/env python3
"""Strict check of a G1 gap matrix (lab checks L1 and L4). Standard library only.
usage: matrixlint.py FEATURES.json MATRIX.md [--run RUN_DIR] [--clones CLONES_DIR]
MATRIX.md: tables with a 'status' column. First column = feature id; a column whose name holds
'component' or 'service'; a column 'evidence' with refs split by ';' or ',': path or path:line[-line].
Exit 0 only when there are no errors. Does NOT judge whether the cited line proves the claim."""
import json, os, re, sys
A = sys.argv[1:]
def opt(n, d):
    return A[A.index(n)+1] if n in A else d
feats = [f['id'] for f in json.load(open(A[0], encoding='utf-8'))]
matrix = os.path.abspath(A[1])
RUN = os.path.abspath(opt('--run', '/home/user/MagnaOS/devtank/run1'))
CLONES = os.path.abspath(opt('--clones', '/tmp/claude-0/s/810509977660/bench'))

def cells(line):
    return [c.strip().replace('\\|', '|') for c in re.split(r'(?<!\\)\|', line.strip().strip('|'))]

rows, hdr = [], None
for no, line in enumerate(open(matrix, encoding='utf-8').read().splitlines(), 1):
    if not line.strip().startswith('|'): hdr = None; continue
    c = cells(line)
    if all(set(x) <= set('-: ') for x in c): continue
    if hdr is None: hdr = [x.lower() for x in c]; continue
    if 'status' in hdr: rows.append((no, c[0].strip('`* ').lower(), dict(zip(hdr, c))))

def resolve(path):
    for base in (os.path.dirname(matrix), RUN, CLONES):
        p = os.path.normpath(os.path.join(base, path))
        if os.path.exists(p): return p
    return None

errors = []
def err(i, code, msg): errors.append(f'{code:12} {i:14} {msg}')
seen = {}
for no, i, r in rows:
    seen.setdefault(i, []).append(no)
for f in feats:
    if f not in seen: err(f, 'NOROW', 'feature has no row')
    elif len(seen[f]) > 1: err(f, 'DUPLICATE', f'rows at matrix lines {seen[f]}')
for i in seen:
    if i not in feats: err(i, 'UNKNOWNID', f'not a feature id (line {seen[i][0]})')

count = {'covered': 0, 'partial': 0, 'missing': 0}
for no, i, r in rows:
    if i not in feats: continue
    text = ' '.join(r.values()).lower()
    nrh = 'not run here' in text
    m = re.fullmatch(r'(covered|partial|missing)(\s*\(?not run here\)?)?', r.get('status', '').lower().strip('`* '))
    if not m: err(i, 'STATUS', f"'{r.get('status','')}' is not covered, partial, or missing"); st = None
    else: st = m.group(1); count[st] += 1
    comp = next((v for k, v in r.items() if 'component' in k or 'service' in k), '').strip('`-? ')
    if not comp or comp.lower() in ('tbd', 'todo', 'none', 'n/a'): err(i, 'NOCOMPONENT', 'no component or AURORA service named')
    elif st == 'missing' and 'aurora' not in comp.lower(): err(i, 'NOSERVICE', f"missing row must name an AURORA service, got '{comp}'")
    good_clone_line = run_file = False; nref = 0
    for tok in re.split(r'[;,]', r.get('evidence', '')):
        tok = tok.strip().strip('`')
        mm = re.fullmatch(r'([^\s:]+?)(?::(\d+)(?:-(\d+))?)?', tok)
        if not mm or not ('/' in mm[1] or re.search(r'\.\w{1,6}$', mm[1])): continue   # free text
        p = resolve(mm[1])
        if not p: err(i, 'BADPATH', f'{mm[1]} not found'); continue
        if mm[2]:
            if not os.path.isfile(p): err(i, 'BADLINE', f'{mm[1]} is not a file'); continue
            L = open(p, encoding='utf-8', errors='ignore').read().splitlines()
            a, b = int(mm[2]), int(mm[3] or mm[2])
            if not (1 <= a <= b <= len(L)): err(i, 'BADLINE', f'{tok}: file has {len(L)} lines'); continue
            if not ''.join(L[a-1:b]).strip(): err(i, 'BADLINE', f'{tok}: cited text is blank'); continue
        elif os.path.isdir(p) or os.path.getsize(p) == 0: err(i, 'WEAKREF', f'{mm[1]} is a folder or empty'); continue
        nref += 1
        if p.startswith(CLONES + os.sep) and mm[2]: good_clone_line = True
        if p.startswith(RUN + os.sep) and not p.startswith(os.path.join(RUN, 'bench', 'spec') + os.sep): run_file = True
    if not nref: err(i, 'NOEVIDENCE', 'no resolvable file reference')
    if nrh:
        if not good_clone_line: err(i, 'L4LINE', 'not run here, but no clone file:line')
        if not re.search(r'not run here\)?\s*[:,]?\s*(because|needs|requires|only)\b|\b(because|needs|requires)\b', text):
            err(i, 'L4WHY', "not run here, but no reason (write 'because', 'needs', or 'requires')")
    elif st == 'covered' and not run_file:
        err(i, 'NOTRUN', "covered needs saved output in the run folder, or the words 'not run here'")
    if st == 'partial' and 'lacks' not in text and 'missing:' not in text:
        err(i, 'NOGAP', "partial row must name what is missing ('lacks ...' or 'missing: ...')")

for e in errors: print(e)
print(f"LINT rows={len(rows)} features={len(feats)} covered={count['covered']} partial={count['partial']} missing={count['missing']} errors={len(errors)}")
sys.exit(1 if errors else 0)
