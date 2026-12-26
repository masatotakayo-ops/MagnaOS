#!/usr/bin/env python3
"""AURORA licence gate (the contract). Exit 1 if any bill-of-materials row is BLOCK.
mode: linked  = compiled or imported into an AURORA process or app shell
      service = separate process or container, reached over a network, socket, or CLI
      host    = fetched and run by the customer (a Store install); AURORA ships no copy
Engineering rule for build checks, not legal advice."""
import json, re, sys, pathlib

def klass(t):
    if t.startswith(('Apache-', 'MIT', 'BSD-', 'ISC')): return 'permissive'
    if t.startswith(('MPL-', 'EPL-', 'LGPL-')):         return 'weak'
    if t.startswith('AGPL-'):                           return 'network'
    if t.startswith('GPL-'):                            return 'strong'
    if t == 'LicenseRef-LiveKit-Model':                 return 'model'
    if t in ('LicenseRef-SustainableUse','SSPL-1.0','BUSL-1.1','Elastic-2.0') or t.startswith('CC-BY-NC'):
        return 'restricted'
    return 'unknown'

def one(k, mode, dist, mod):
    """-> (rank, verdict, duty). rank 0 OK, 1 DUTY, 2 BLOCK."""
    if k == 'unknown':    return (2,'BLOCK','no recorded licence')
    if k == 'permissive': return (1,'DUTY','keep notices') if dist else (0,'OK','')
    if mode == 'host':
        return (0,'OK','customer accepts the licence') 
    if k == 'restricted': return (2,'BLOCK','needs a vendor licence to ship')
    if k == 'model':      return (1,'DUTY','only inside LiveKit Agents; no training other models on output; keep notice')
    if k in ('strong','network') and mode == 'linked': return (2,'BLOCK','would force AURORA code open')
    duty = []
    if dist:                    duty.append('offer source of this part')
    if mod and k == 'weak':     duty.append('publish changed files')
    if mod and k != 'weak':     duty.append('publish changes to this program')
    return (1,'DUTY','; '.join(duty)) if duty else (0,'OK','')

def judge(row):
    args = (row['mode'], row['distributed'], row['modified'])
    alts = []                                   # OR: we pick the best; AND: all apply
    for alt in row['licence'].split(' OR '):
        parts = [one(klass(p.strip()), *args) for p in alt.split(' AND ')]
        worst = max(parts, key=lambda x: x[0])
        duty = '; '.join(sorted({p[2] for p in parts if p[2]}))
        alts.append((worst[0], worst[1], duty, alt))
    return min(alts, key=lambda x: x[0])

def main(path):
    base = pathlib.Path(path).parent
    bad = 0
    for row in json.load(open(path)):
        p = base / row['evidence']
        found = p.is_file() and re.search(row['pattern'], p.read_text(errors='replace'), re.M)
        rank, v, duty, alt = judge(row)
        if not found: rank, v, duty = 2, 'BLOCK', 'evidence not found'
        bad += rank == 2
        print(f"{v:5} {row['name']:25} {row['mode']:7} {alt:40} {duty}")
    print(f"BLOCKED={bad}")
    return 1 if bad else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else 'bom.json'))
