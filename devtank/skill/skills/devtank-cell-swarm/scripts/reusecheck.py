#!/usr/bin/env python3
"""Reuse-first search for gaps, run once by the orchestrator and cached for every cell.

Usage:
  reusecheck.py QUERIES.json CACHE_DIR [--only id,id] [--blueprint N] [--clone N] [--allow-copyleft]
      QUERIES.json maps a feature id to 1 to 3 short queries of 2 to 4 words each, written the
      way a repository would describe itself: {"meetings": ["video conferencing server", "meeting bot"]}.
      For each id with no cache file yet, it runs the vendored reuse-first `find` for each query,
      merges and ranks the results, runs `blueprint` on the top N (default 1), and writes
      CACHE_DIR/<id>.json. Existing cache files are never re-fetched (pay once).
      --clone N (default 1) shallow-clones the top N non-excluded results into CACHE_DIR/repos/,
      read-only, so cells can read the code; clones are not rate limited like the API.
      --blueprint N (default 0) also asks the GitHub API for each top result's architecture.
Standard library only. Uses the GitHub search API; set GITHUB_TOKEN for higher limits.
"""
import json, os, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'vendor' / 'reuse-first'))
import core  # noqa: E402

def retry(fn, *args):
    """GitHub allows about 10 searches a minute without a token: wait out a rate limit once."""
    try: return fn(*args)
    except Exception as e:
        if 'rate limit' not in str(e).lower(): raise
        time.sleep(65); return fn(*args)


def main():
    a = sys.argv[1:]
    if len(a) < 2: print(__doc__); return
    qs = json.load(open(a[0], encoding='utf-8')); out = Path(a[1]); out.mkdir(parents=True, exist_ok=True)
    only = set(a[a.index('--only') + 1].split(',')) if '--only' in a else None
    nbp = int(a[a.index('--blueprint') + 1]) if '--blueprint' in a else 0
    ncl = int(a[a.index('--clone') + 1]) if '--clone' in a else 1
    cop = '--allow-copyleft' in a
    done = skipped = 0
    for fid, queries in qs.items():
        if only and fid not in only: continue
        f = out / f'{fid}.json'
        if f.exists(): skipped += 1; continue
        seen, res, errs = set(), [], []
        for q in queries[:3]:
            try:
                for r in retry(core.find, q, 8, cop):
                    if r.get('full_name') not in seen:
                        seen.add(r.get('full_name')); r['query'] = q; res.append(r)
            except Exception as e:  # rate limits and network errors are recorded, never invented around
                errs.append(f'{q}: {e}')
            time.sleep(2)
        res.sort(key=lambda r: (-(r.get('score') or 0), r.get('excluded') != []))
        bps = []
        for r in [r for r in res if not r.get('excluded')][:nbp]:
            try: bps.append(retry(core.blueprint, r['full_name']))
            except Exception as e: errs.append(f"blueprint {r['full_name']}: {e}")
            time.sleep(2)
        clones = []
        import subprocess
        for r in [r for r in res if not r.get('excluded')][:ncl]:
            d = out / 'repos' / r['full_name'].replace('/', '__')
            if not d.exists():
                d.parent.mkdir(parents=True, exist_ok=True)
                p = subprocess.run(['git', 'clone', '-q', '--depth', '1', r['url'] + '.git', str(d)], capture_output=True, text=True, timeout=300)
                if p.returncode: errs.append(f"clone {r['full_name']}: {p.stderr.strip()[:200]}"); continue
                subprocess.run(['chmod', '-R', 'a-w', str(d)])
            clones.append(str(d))
        json.dump({'id': fid, 'clones': clones, 'queries': queries, 'fetched': time.strftime('%Y-%m-%d %H:%M'),
                   'results': res[:10], 'blueprints': bps, 'errors': errs}, open(f, 'w'), indent=1)
        done += 1
        top = res[0]['full_name'] if res else 'nothing found'
        print(f'{fid:14} {len(res):2} found, top: {top}' + (f'  ({len(errs)} errors)' if errs else ''))
    print(f'REUSE searched={done} cached_already={skipped}')

if __name__ == '__main__':
    main()
