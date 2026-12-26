"""Read lock files -> packages: (ecosystem, name, version) with prod/dev, and where each comes from."""
import json, re, pathlib, tomllib, collections, yaml

def cargo(lock):
    lock = pathlib.Path(lock); d = tomllib.load(open(lock, "rb"))["package"]
    by = collections.defaultdict(list)
    for p in d: by[p["name"]].append(p)
    def find(spec):                       # "name" | "name ver" | "name ver (src)"
        a = spec.split(" "); c = by.get(a[0], [])
        return [p for p in c if len(a) < 2 or p["version"] == a[1]]
    manifests = {}
    for m in lock.parent.rglob("Cargo.toml"):
        if "node_modules" in m.parts or "target" in m.parts: continue
        t = tomllib.load(open(m, "rb"))
        if "package" in t: manifests[t["package"]["name"]] = t
    def devonly(t):                       # dependency names a member lists ONLY under dev-dependencies
        dev, prod = set(), set()
        for s in [t] + list(t.get("target", {}).values()):
            for sec, out in (("dependencies", prod), ("build-dependencies", prod), ("dev-dependencies", dev)):
                for k, v in s.get(sec, {}).items():
                    out.add(v.get("package", k) if isinstance(v, dict) else k)
        return dev - prod
    members = [p for p in d if "source" not in p]
    def walk(prod_only):
        seen, parent = set(), {}
        q = [(p["name"], p["version"]) for p in members]; seen.update(q)
        while q:
            n, v = q.pop(0)
            p = next(x for x in by[n] if x["version"] == v)
            skip = devonly(manifests[n]) if prod_only and "source" not in p and n in manifests else set()
            for s in p.get("dependencies", []):
                for c in find(s):
                    k = (c["name"], c["version"])
                    if c["name"] in skip or k in seen: continue
                    seen.add(k); parent[k] = (n, v); q.append(k)
        return seen, parent
    prod, parent = walk(True)
    out = []
    for p in d:
        if "source" not in p: continue
        k = (p["name"], p["version"]); chain = [k]
        while chain[-1] in parent: chain.append(parent[chain[-1]])
        git = p["source"] if p["source"].startswith("git+") else None
        out.append(dict(eco="cargo", name=k[0], version=k[1], prod=k in prod, git=git,
                        via=" < ".join(f"{a}@{b}" for a, b in chain[1:4]), declared=None))
    missing = [n["name"] for n in members if n["name"] not in manifests]
    return out, dict(members=len(members), no_manifest=missing)

def npm(lock):
    d = json.load(open(lock)); out = []
    for path, p in d["packages"].items():
        if "node_modules/" not in path or p.get("link"): continue
        lic = p.get("license")
        out.append(dict(eco="npm", name=p.get("name") or path.rsplit("node_modules/", 1)[1], version=p["version"],
                        prod=not (p.get("dev") or p.get("devOptional")), git=None, via=path,
                        declared=lic if isinstance(lic, str) else None))
    return out, {}

def pnpm(lock):
    out, seen_all = {}, {}
    for d in yaml.safe_load_all(open(lock)):
        if not d or "packages" not in d: continue
        snaps = d.get("snapshots", {})
        def key(name, ver):
            if ver.startswith(("link:", "file:")): return None
            k = f"{name}@{ver}"
            return k if k in snaps else (ver if ver in snaps else k)
        start = []
        for imp, v in d["importers"].items():
            for sec in ("dependencies", "optionalDependencies"):
                start += [(key(n, str(x["version"])), imp) for n, x in v.get(sec, {}).items()]
        prod, q = {}, [(k, w) for k, w in start if k]
        while q:
            k, w = q.pop(0)
            if k in prod: continue
            prod[k] = w
            s = snaps.get(k) or {}
            for sec in ("dependencies", "optionalDependencies"):
                q += [(key(n, str(x)), k.split("(")[0]) for n, x in s.get(sec, {}).items() if key(n, str(x))]
        prodbase = {k.split("(")[0]: w for k, w in prod.items()}
        for k in d["packages"]:
            base = k.split("(")[0]; name, ver = base.rsplit("@", 1)
            git = ver if ver.startswith(("http", "git")) else None
            r = dict(eco="npm", name=name, version=ver, prod=base in prodbase, git=git,
                     via=prodbase.get(base, "dev tree"), declared=None)
            if base not in out or r["prod"]: out[base] = r
    return list(out.values()), {}

LOCKS = [  # (component, mode for the gate, lock path under the bench root)
    ("AgentVerse", "service", "AgentVerse-OS/cloudd/Cargo.lock"),
    ("AgentVerse", "service", "AgentVerse-OS/agentd/Cargo.lock"),
    ("AgentVerse", "service", "AgentVerse-OS/agents/Cargo.lock"),
    ("AgentVerse", "service", "AgentVerse-OS/desktop/package-lock.json"),
    ("AgentVerse", "service", "AgentVerse-OS/agents/ui/package-lock.json"),
    ("Buzz", "service", "buzz/Cargo.lock"),
    ("Buzz", "service", "buzz/pnpm-lock.yaml"),
    ("Buzz", "service", "buzz/previews/invite-video/package-lock.json"),
    ("Tauri", "linked", "tauri/Cargo.lock"),
    ("Tauri", "linked", "tauri/pnpm-lock.yaml"),
]
def read(root, rel):
    f = cargo if rel.endswith("Cargo.lock") else pnpm if rel.endswith(".yaml") else npm
    return f(pathlib.Path(root) / rel)
