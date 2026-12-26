#!/usr/bin/env python3
"""Plants one defect at a time in a clean 55-row fixture and compares matrixlint with gapfind.
The fixture rows are placeholders that exercise the checker; they are NOT feature assessments."""
import json, os, re, subprocess as sp
W = os.path.dirname(os.path.abspath(__file__)); RUN = os.path.abspath(W + '/../../..')
F = RUN + '/bench/spec/features.json'
GF = '/home/user/MagnaOS/devtank/skill/skills/devtank-cell-swarm/scripts/gapfind.py'
ids = [f['id'] for f in json.load(open(F))]
HEAD = '| id | status | component or service | evidence | note |\n|---|---|---|---|---|\n'
LIC = '/tmp/claude-0/s/810509977660/bench/AgentVerse-OS/LICENSE'
def row(i, st='covered', comp='AgentVerse', ev=LIC + ':2; ' + LIC, note='not run here because fixture'):
    return f'| {i} | {st} | {comp} | {ev} | {note} |\n'
def doc(first, extra=''):
    return HEAD + first + ''.join(row(i) for i in ids[1:]) + extra
i = ids[0]
cases = {
 'clean': doc(row(i)),
 'row removed': doc(''),
 'duplicate row, second says missing first': doc(row(i, 'missing', 'AURORA kernel') + row(i)),
 "status 'not covered'": doc(row(i, 'not covered')),
 'no component': doc(row(i, comp='')),
 'partial with no evidence': doc(row(i, 'partial', ev='', note='lacks x')),
 'line number past end of file': doc(row(i, ev=LIC + ':99999; ' + LIC)),
 'URL that was never opened': doc(row(i, ev='http://example.invalid/x', note='')),
 'covered, never run, not labelled': doc(row(i, note='')),
 'not run here without a line': doc(row(i, ev=LIC)),
 'valid row citing only path:line': doc(row(i, ev=LIC + ':2')),
 'later summary table overwrites a row': doc(row(i, 'missing', 'AURORA kernel'), '\n| feature | owner |\n|---|---|\n| ' + i + ' | covered |\n'),
}
print(f"{'case':42} {'matrixlint':22} gapfind.py")
for name, text in cases.items():
    p = W + '/fixture.md'; open(p, 'w').write(text)
    a = sp.run(['python3', W + '/matrixlint.py', F, p], capture_output=True, text=True)
    codes = sorted({l.split()[0] for l in a.stdout.splitlines()[:-1]})
    b = sp.run(['python3', GF, 'matrix', F, p], capture_output=True, text=True).stdout.splitlines()
    first = next(l.split()[0] for l in b if len(l.split()) > 1 and l.split()[1] == i)
    print(f"{name:42} {(','.join(codes) or 'pass'):22} {i}={first}; {b[-1][5:]}")
os.remove(W + '/fixture.md')
