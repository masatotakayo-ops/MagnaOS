#!/usr/bin/env python3
"""Does every citation in a gap matrix resolve under the PLAIN command (matrix folder only)?
  plaincheck.py MATRIX.md [--all-columns] [-v]   strict check, no --roots
  plaincheck.py --selftest MATRIX.md             planted defects
A citation is a token with a '/' and a file suffix, a LICENSE or COPYING style name, or a
trailing :line. It passes only if the file exists from the matrix folder and the line is inside it."""
import os, re, sys, subprocess, shutil, tempfile
G = '/home/user/MagnaOS/devtank/skill/skills/devtank-cell-swarm/scripts'
sys.path.insert(0, G); sys.dont_write_bytecode = True
from gapfind import table_rows
F = '/home/user/MagnaOS/devtank/run1/bench/spec/features.json'
CITE = re.compile(r'(?:run1:)?[A-Za-z0-9_.\-]+(?:/[A-Za-z0-9_.@\-]+)+(?::(\d+)(?:-(\d+))?)?')
FILEISH = re.compile(r'(\.[A-Za-z0-9]{1,8}|LICENSE|COPYING|Dockerfile|Makefile)$')

def rows(path):
    md = open(path, encoding='utf-8').read()
    gap = md.split('## 2.')[0]
    return [r for r in table_rows(gap) if 'evidence' in r and 'status' in r]

def cites(text):
    for m in CITE.finditer(text):
        p = m.group(0).rstrip('.')
        if '://' in text[max(0, m.start()-8):m.start()+3] or text[m.start()-1:m.start()] == '/': continue
        f = re.sub(r':\d+(-\d+)?$', '', p)
        if m.group(1) or FILEISH.search(f): yield p, f, int(m.group(2) or m.group(1) or 0)

def check(path, allcols=False):
    base = os.path.dirname(os.path.abspath(path)); bad = {}; n = 0; rs = rows(path)
    for r in rs:
        rid = next(iter(r.values())).strip('` ')
        text = ' ; '.join(r.values()) if allcols else r['evidence']
        got = list(cites(text))
        if r['status'].startswith(('covered', 'partial')) and not list(cites(r['evidence'])):
            bad.setdefault(rid, []).append('no file citation')
        for p, f, line in got:
            n += 1
            q = os.path.join(base, f[5:] if f.startswith('run1:') else f)
            if f.startswith('run1:'): q = os.path.join('/home/user/MagnaOS/devtank/run1', f[5:])
            if not os.path.isfile(q): bad.setdefault(rid, []).append('missing ' + p)
            elif line and line > sum(1 for _ in open(q, 'rb')): bad.setdefault(rid, []).append('line past end ' + p)
    return rs, n, bad

def plain(path):
    return subprocess.run([sys.executable, '-B', G + '/gapfind.py', 'matrix', F, path], capture_output=True, text=True).stdout.strip().splitlines()[-1]

def report(path, allcols, verbose):
    rs, n, bad = check(path, allcols)
    st = {k: sum(r['status'].startswith(k) for r in rs) for k in ('covered', 'partial', 'missing')}
    cov = {next(iter(r.values())).strip('` ') for r in rs if r['status'].startswith('covered')}
    print(f"rows={len(rs)} stated covered={st['covered']} partial={st['partial']} missing={st['missing']}")
    print('plain gapfind:', plain(path))
    print(f"citations={n} bad={sum(map(len, bad.values()))} bad_rows={len(bad)} covered_rows_fully_resolving={len(cov - set(bad))}")
    if verbose:
        for k, v in bad.items(): print('  ', k, '|', '; '.join(v[:3]), f'({len(v)})')
    return bad

def selftest(path):
    base = os.path.dirname(os.path.abspath(path))
    md = open(path, encoding='utf-8').read()
    head, sep, tail = md.partition('## 2.')
    covered = [l for l in head.splitlines() if re.match(r'\| *\w+ *\| *covered *\|', l)]
    def swap(line, fn):
        c = line.split('|'); c[5] = fn(c[5]); return '|'.join(c)
    plants = {
      'file renamed': lambda e: re.sub(r'(AgentVerse-OS/\S+?)\.rs', r'\1_gone.rs', e, count=1),
      'line past end': lambda e: re.sub(r'(AgentVerse-OS/[^ ;:]+):\d+', r'\1:999999', e, count=1),
      'clone folder wrong': lambda e: e.replace('AgentVerse-OS/', 'AgentVerse/', 1),
      'all sources fake, proof kept': lambda e: ' NOPE/x.rs:1; ev/proof/chains.txt ',
      'no citation at all': lambda e: ' see source ',
    }
    target = next(l for l in covered if 'AgentVerse-OS/' in l and '.rs:' in l)
    rid = target.split('|')[1].strip(); before = check(path)[2].get(rid, [])
    caught = 0; tmp = os.path.join(base, '_plant.md')
    try:
        for name, fn in plants.items():
            open(tmp, 'w').write(md.replace(target, swap(target, fn)))
            hit = len(check(tmp)[2].get(rid, [])) > len(before); caught += hit
            print(f"{name:30} row={rid} plaincheck={'CAUGHT' if hit else 'MISSED'} | {plain(tmp)}")
        m = md
        for l in covered: m = m.replace(l, swap(l, lambda e: ' NOPE/x.rs:1; ev/proof/chains.txt '))
        open(tmp, 'w').write(m)
        print(f"every covered row faked ({len(covered)}): plain gapfind says {plain(tmp)}; plaincheck bad rows added={len(set(check(tmp)[2]) - set(check(path)[2]))}")
    finally:
        os.remove(tmp)
    print(f"{caught} of {len(plants)} plants caught")

if __name__ == '__main__':
    a = sys.argv[1:]
    p = [x for x in a if not x.startswith('-')][0]
    if '--selftest' in a: selftest(p)
    else: sys.exit(1 if report(p, '--all-columns' in a, '-v' in a) else 0)
