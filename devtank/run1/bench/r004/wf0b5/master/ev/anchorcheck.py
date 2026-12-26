#!/usr/bin/env python3
"""anchorcheck: does a cited source line show behaviour, or only a name?
  anchorcheck.py anchors [BENCH]        resolve anchors.py to path:line; exit 1 if any is absent or in test code
  anchorcheck.py matrix M.md [BENCH]    list non-missing rows whose every source citation is weak
Weak = comment, constant or type declaration, doc, manifest, html, or test code.
A 'code' line is NOT proof either; it only passes this filter."""
import re, sys, os
DEF = '/tmp/claude-0/s/810509977660/bench'
def lines(p): return open(p, errors='replace').read().split('\n')
def test_start(L):
    for i, l in enumerate(L[:-1]):
        if l.startswith('#[cfg(test)]') and re.match(r'\s*(pub\s+)?mod\s', L[i+1]): return i+1
    return 10**9
def kind(path, n, L):
    if re.search(r'\.(md|toml|json|html|txt)$|LICENSE|README', path): return 'doc'
    if re.search(r'(^|/)tests?/|_tests?\.(rs|py|go)$|test_[^/]*\.py$|\.test\.', path) or n >= test_start(L): return 'test'
    s = L[n-1].strip()
    if not s or re.match(r'(//|#(?!\[)|\*|/\*|"""|--)', s): return 'comment'
    if re.match(r'(pub(\([a-z]+\))?\s+)?(const|static|struct|enum|type|trait|use|mod)\b|KIND_\w+,|[A-Z_0-9]+\s*=', s): return 'decl'
    return 'code'
def anchors(bench):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from anchors import A
    bad = 0
    for feat, cap, path, after, rx in A:
        L = lines(f'{bench}/{path}'); start = 0
        if after: start = next((i for i, l in enumerate(L) if re.search(after, l)), len(L))
        hit = next((i+1 for i in range(start, min(len(L), test_start(L)-1)) if re.search(rx, L[i])), None)
        if hit is None: bad += 1; print(f'ABSENT\t{feat}\t{cap}\t{path}'); continue
        print(f'OK\t{feat}\t{cap}\t{path}:{hit}\t{L[hit-1].strip()[:80]}')
    print(f'{len(A)-bad} of {len(A)} anchors found'); return 1 if bad else 0
def matrix(m, bench):
    weak = []; n = 0
    for row in lines(m):
        c = [x.strip() for x in row.strip().strip('|').split('|')]
        if len(c) < 4 or c[1] not in ('covered', 'partial'): continue
        ev = c[4] if len(c) > 4 and re.search(r':\d+', c[4]) else c[3]
        k = []
        for p, a in re.findall(r'([\w./\-]+):(\d+)', ev):
            f = f'{bench}/{p}'
            if not os.path.isfile(f): k.append((p, a, 'unresolved')); continue
            L = lines(f)
            if int(a) <= len(L): k.append((p, a, kind(p, int(a), L)))
        if not k: continue
        n += 1
        if all(x[2] != 'code' for x in k): weak.append((c[0], c[1], ' '.join(f'{p}:{a}[{t}]' for p, a, t in k)))
    for w in weak: print('WEAK', *w, sep='\t')
    print(f'{len(weak)} of {n} covered or partial rows with citations rest only on non-behaviour lines')
    return 0
if __name__ == '__main__':
    a = sys.argv[1:]
    sys.exit(anchors(a[1] if len(a) > 1 else DEF) if a[0] == 'anchors' else matrix(a[1], a[2] if len(a) > 2 else DEF))
