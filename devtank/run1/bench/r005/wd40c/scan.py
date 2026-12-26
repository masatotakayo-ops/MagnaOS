#!/usr/bin/env python3
"""Offline. python3 scan.py BENCH_ROOT [outdir]  -> transitive.tsv, bom_full_{stock,override}.json, gate output."""
import json, sys, pathlib, collections, contextlib, io, os, re
W = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(W)); sys.dont_write_bytecode = True
from locks import LOCKS, read
from spdx import rank
ROOT = pathlib.Path(sys.argv[1]).resolve(); OUT = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else W).resolve()
LIC = json.load(open(os.environ.get("LICENCES", W / "licences.json")))["packages"]
rows, stats, notes = {}, [], []
OVR = {}                                   # licence read from the package's own licence file, saved in upstream/
for k, (lic, f, pat) in json.load(open(W / "overrides.json")).items():
    f = pathlib.Path(os.environ.get("UPSTREAM", W)) / f
    if f.is_file() and re.search(pat, f.read_text(errors="replace"), re.M): OVR[k] = dict(src="licence-file " + f.name, lic=[lic])
for comp, mode, rel in LOCKS:
    pk, info = read(ROOT, rel)
    stats.append((rel, len(pk), sum(p["prod"] for p in pk)))
    if info.get("no_manifest"): notes.append(f"{rel}: members without a manifest (dev deps counted as prod): {info['no_manifest']}")
    for p in pk:
        k = (comp, p["eco"], p["name"], p["version"])
        key = f'{p["eco"]}:{p["name"]}@{p["version"]}'
        a = OVR.get(key) or LIC.get(key, {})
        lics = a.get("lic") or ([p["declared"]] if p["declared"] else [])
        expr = " AND ".join(f"({x})" if len(lics) > 1 else x for x in lics)
        r = rows.setdefault(k, dict(component=comp, mode=mode, eco=p["eco"], name=p["name"], version=p["version"],
              licence=expr, cls=rank(expr) if expr else "unknown", prod=False, lock=rel, via=p["via"],
              source=a.get("src", "lock file" if p["declared"] else "none"), declared=p["declared"]))
        if p["declared"]: r["declared"] = p["declared"]
        if p["prod"] and not r["prod"]: r.update(prod=True, lock=rel, via=p["via"])
rows = [rows[k] for k in sorted(rows)]
cols = "component eco name version licence cls prod source lock via".split()
(OUT / "transitive.tsv").write_text("\n".join(["\t".join(cols)] + ["\t".join(str(r[c]) for c in cols) for r in rows]) + "\n")
print("## lock files (entries, of them shipped)")
for s in stats: print(f"{s[1]:5} {s[2]:5}  {s[0]}")
for n in notes: print("NOTE", n)
both = [r for r in rows if r["declared"] and r["source"] == "deps.dev"]
dis = [r for r in both if rank(r["declared"]) != r["cls"]]
print(f"## distinct component packages: {len(rows)}; shipped: {sum(r['prod'] for r in rows)}")
print(f"## cross-check: {len(both)} have both a lock-file licence and a deps.dev answer; class differs on {len(dis)}")
for r in dis: print(f"  {r['name']}@{r['version']} lock={r['declared']} deps.dev={r['licence']} shipped={r['prod']}")
c = collections.Counter((r["cls"], r["prod"]) for r in rows)
print("## class: shipped / dev only"); 
for k in ("permissive", "weak", "strong", "network", "restricted", "unknown"): print(f"  {k:10} {c[k, True]:5} / {c[k, False]}")
flag = [r for r in rows if r["cls"] != "permissive"]
print("## every non-permissive package")
for r in sorted(flag, key=lambda r: (not r["prod"], r["cls"], r["component"], r["name"])):
    print(f"  {'SHIP' if r['prod'] else 'dev '} {r['cls']:8} {r['component']:10} {r['eco']}:{r['name']}@{r['version']} [{r['licence'] or '?'}] {r['source'].split()[0]} <- {r['via']}")
# one bill of materials: the earlier rows + NOCA archive rows + every shipped non-permissive package
ev = W.parent.parent / "r004/w40d2"
def absolute(b):
    for r in b:
        p = pathlib.Path(r["evidence"])
        if not p.is_absolute(): r["evidence"] = str(next(x for x in (ev / "ev" / p, ev / p) if x.exists()))
    return b
N = str(ROOT / "NOCA") + "/"
def row(n, lic, mode, evd, pat): return dict(name=n, licence=lic, mode=mode, distributed=True, modified=False, evidence=evd, pattern=pat)
noca = [row("noca-mouseinfo-0.1.3", "GPL-3.0-or-later", "service", N + "controllers/scripts/stage_package.py", r'"mouseinfo", "0\.1\.3"\): \("GPL-3\.0-or-later"'),
        row("noca-image-libreadline", "GPL-3.0-or-later", "service", N + "agent/compliance/COPYLEFT_USAGE.md", r"libreadline8t64 8\.2 \| GPL-3\.0-or-later"),
        row("noca-service-archives", "LicenseRef-outbound-not-established", "service", N + "third_party/inventories/controllers/FULL_RELEASE_REVIEW.md", "does not establish the outbound terms")]
# native code a -sys crate downloads at build time: crate metadata (Apache-2.0) does not show it
native = [row("buzz-voice-espeak-ng (static, via sherpa-onnx-sys)", "GPL-3.0-or-later", "service", str(W / "upstream/sherpa-onnx-sys-1.13.4.build.rs"), r'^    "espeak-ng",')]
def lic_for_gate(x):                      # the gate takes flat "A OR B" / "A AND B"; hand it the class it must see
    return {"weak": "MPL-2.0", "strong": "GPL-3.0", "network": "AGPL-3.0"}.get(x["cls"], "LicenseRef-unknown" if x["cls"] == "unknown" else "LicenseRef-SustainableUse")
(OUT / "licence_evidence.tsv").write_text("".join(f"{r['eco']}:{r['name']}@{r['version']}|{r['licence']}|{r['source']}\n" for r in flag))
new = [row(f"{r['component']}:{r['eco']}:{r['name']}@{r['version']}", lic_for_gate(r), r["mode"], str(OUT / "licence_evidence.tsv"),
           re.escape(f"{r['eco']}:{r['name']}@{r['version']}|{r['licence']}|")) for r in flag if r["prod"]]
import importlib.util
sp = importlib.util.spec_from_file_location("g", ev / "ev/licence_gate.py"); g = importlib.util.module_from_spec(sp); sp.loader.exec_module(g)
old = g.klass; g.klass = lambda t: "restricted" if t == "LicenseRef-RSALv2" else old(t)
base = json.load(open(ev / "ev/bom_stock.json"))
for name in ("stock", "override"):
    b = absolute(json.load(open(ev / f"ev/bom_{name}.json"))) + noca + native + new
    p = OUT / f"bom_full_{name}.json"; p.write_text(json.dumps(b, indent=1))
    o = io.StringIO()
    with contextlib.redirect_stdout(o): g.main(str(p))
    lines = o.getvalue().strip().split("\n")
    print(f"## gate {name}: {len(b)} rows, {lines[-1]}")
    for l in lines:
        if "espeak-ng (static" in l: print("  " + l)
        if l.startswith("BLOCK "): print("  " + l)

dep = [str(t.relative_to(ROOT)) for t in (ROOT / "buzz").rglob("Cargo.toml") if t.parent.name != "buzz-voice"
       and re.search(r"^\s*buzz-voice\b\s*[=.]", t.read_text(), re.M)]
print("## Buzz crates that depend on buzz-voice:", dep or "none")
g2 = dict(native[0], mode="linked")
print("## if AURORA linked buzz-voice:", g.judge(g2)[1], g.judge(g2)[2] or "would force AURORA code open")
