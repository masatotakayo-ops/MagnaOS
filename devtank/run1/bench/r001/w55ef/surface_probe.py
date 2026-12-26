#!/usr/bin/env python3
"""L2 probe: AgentVerse OS licence, language, build commands, HTTP surface.
usage: python3 -I surface_probe.py <AgentVerse-OS clone>   (read-only, ~1 s)"""
import sys, re, json, subprocess, collections, pathlib
R = pathlib.Path(sys.argv[1])
def lines(p): return (R/p).read_text(errors="replace").split("\n")
def find(p, pat):
    return [(i+1, l.strip()) for i, l in enumerate(lines(p)) if re.search(pat, l)]
print("## commit", subprocess.check_output(["git","-C",str(R),"rev-parse","HEAD"],text=True).strip())
print("\n## licence")
print("LICENSE:1-2", " ".join(x.strip() for x in lines("LICENSE")[:3] if x.strip()))
for c in ["cloudd","agents","agentd"]:
    f = f"{c}/Cargo.toml"; h = find(f, r'^license\s*=')
    print(f, f"{h[0][0]} {h[0][1]}" if h else "no licence field (root LICENSE applies)")
for f in ["desktop/package-lock.json","agents/ui/package-lock.json"]:
    pk = json.loads((R/f).read_text())["packages"]
    bad = {k.split("node_modules/")[-1]: v.get("license") for k,v in pk.items() if k and (v.get("license") is None or "GPL" in str(v.get("license")))}
    print(f, "packages:", len(pk)-1, "GPL-or-unstated:", bad or "none")
print("Rust crate licences: NOT SCANNED (no cargo registry on the bench)")
print("\n## language (lines in tracked files)")
ext = {".rs":"Rust",".svelte":"Svelte",".ts":"TypeScript",".js":"JavaScript",".sh":"Shell",".py":"Python"}
n = collections.Counter()
for f in subprocess.check_output(["git","-C",str(R),"ls-files"],text=True).split("\n"):
    p = R/f
    if p.suffix in ext and not f.startswith("cloudd/static/"):
        top = f.split("/")[0]; n[(top, ext[p.suffix])] += len(p.read_text(errors="replace").splitlines())
for top in ["cloudd","agents","agentd","desktop"]:
    print(top, ", ".join(f"{l} {v}" for (t,l),v in n.most_common() if t==top))
print("\n## build (source install)")
for i,l in find("README.md", r"^(cd (desktop|agentd|agents|cloudd)|sudo DISKS)"): print(f"README.md:{i} {l}")

def routes(path):
    """[(line, path, [METHODS])] from axum .route() calls, test code excluded."""
    src = (R/path).read_text()
    cut = src.find("#[cfg(test)]"); src = src if cut < 0 else src[:cut]
    out = []
    for m in re.finditer(r'\.route\(\s*"([^"]+)"\s*,', src):
        d, i = 1, m.end()
        while d and i < len(src):
            d += {"(":1, ")":-1}.get(src[i], 0); i += 1
        body = src[m.end():i-1]
        ms = re.findall(r'(?:^|\.|::|\s)(get|post|put|patch|delete|any)\(', body)
        out.append((src[:m.start()].count("\n")+1, m.group(1), [x.upper() for x in ms]))
    return out
api = routes("cloudd/src/api.rs")
internal = [r for r in api if r[1].startswith("/api/internal")]
public = [(l, "/api"+p, m) for l,p,m in api if not p.startswith("/api/internal")]
ag = routes("agents/src/main.rs"); ad = routes("agentd/src/main.rs")
txt = (R/"cloudd/src/api.rs").read_text()
oa = re.search(r'#\[openapi\(.*?paths\((.*?)\)\s*,\s*components', txt, re.S).group(1)
oa = [x.strip() for x in oa.split(",") if x.strip()]
ann = {m.group(2): m.group(1) for m in re.finditer(r'#\[utoipa::path\(\w+, path = "([^"]+)".*\n(?:#\[.*\n)*(?:pub )?async fn (\w+)', txt)}
oapaths = {ann.get(f) for f in oa}
print("\n## API surface (method+path pairs)")
for name, rs in [("cloudd public /api", public), ("cloudd internal (loopback+key)", internal), ("agents /agents/*", ag), ("agentd /v1 (in workspace)", ad)]:
    print(f"{name}: {len(rs)} paths, {sum(len(r[2]) for r in rs)} operations")
in_oa = [r for r in public if r[1] in oapaths]
print(f"cloudd OpenAPI lists {len(oa)} handlers ({len(oapaths)} paths); public paths absent from it: {len(public)-len(in_oa)} of {len(public)}")
for i,l in find("cloudd/src/api.rs", r'openapi\.json|API has no|API has\b|no authorization|^struct ApiDoc')[:6]: print(f"cloudd/src/api.rs:{i} {l}")

print("\n## capability -> which service serves it (route counts)")
print(f"{'keyword':12}{'cloudd':>7}{'agents':>7}{'agentd':>7}")
caps = {"projects":r"/projects(/\{name\})?$|/workspace/","grants(gate)":r"/grants","sessions":r"/sessions","permission":r"permission",
 "apps(store)":r"/apps","usage":r"/usage","budgets":r"budgets","backups":r"backups","updates":r"/updates",
 "routines":r"routines|/scheduled|/hooks/","inbox":r"/inbox","search":r"search","skills":r"/skills","chat":r"/chats?\b","voice":r"/voice","push/notify":r"push|notify",
 "users/roles":r"/users|/roles|/groups(/|$)"}
for k,pat in caps.items():
    c = [sum(1 for r in s if re.search(pat, r[1])) for s in (public, ag, ad)]
    print(f"{k:12}{c[0]:>7}{c[1]:>7}{c[2]:>7}")
print("\n## extension points")
for f,pat in [("cloudd/src/model.rs",r"pub provides:"),("cloudd/src/gate.rs",r"External \{ url"),("agents/src/routines.rs",r"schedule \| webhook \| event \| manual|kind of the core feed event"),("agents/src/main.rs",r'hooks/\{token\}'),("README.md",r"user accounts and permissions")]:
    for i,l in find(f,pat)[:2]: print(f"{f}:{i} {l[:110]}")
if len(sys.argv) > 2:
    with open(sys.argv[2],"w") as o:
        for s,rs in [("cloudd",public),("cloudd-internal",internal),("agents",ag),("agentd",ad)]:
            for l,p,m in rs: o.write(f"{s}\t{','.join(m)}\t{p}\t{l}\n")
