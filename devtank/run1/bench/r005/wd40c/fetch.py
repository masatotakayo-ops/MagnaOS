"""One-time network step: ask public registries for licences. Sends only public package names and versions."""
import json, sys, urllib.request, urllib.parse, time, datetime
from locks import LOCKS, read
from spdx import rank
ROOT = sys.argv[1]
def get(url, body=None):
    r = urllib.request.Request(url, data=body and json.dumps(body).encode(),
                               headers={"Content-Type": "application/json", "User-Agent": "licence-scan"})
    return json.load(urllib.request.urlopen(r, timeout=40))
pk, git, declared = set(), {}, {}
for _, _, rel in LOCKS:
    for p in read(ROOT, rel)[0]:
        k = (p["eco"], p["name"], p["version"])
        if p["git"]: git[k] = p["git"]
        else:
            pk.add(k)
            if p["declared"]: declared[k] = p["declared"]
pk = sorted(pk); res = {}
for i in range(0, len(pk), 2000):
    reqs = [{"versionKey": {"system": e.upper(), "name": n, "version": v}} for e, n, v in pk[i:i+2000]]
    tok = None; got = 0
    while True:
        d = get("https://api.deps.dev/v3alpha/versionbatch", dict(requests=reqs, **({"pageToken": tok} if tok else {})))
        for r in d["responses"]:
            q = r["request"]["versionKey"]
            res[f'{q["system"].lower()}:{q["name"]}@{q["version"]}'] = dict(src="deps.dev", lic=r.get("version", {}).get("licenses", []))
        tok = d.get("nextPageToken")
        if not tok: break
print("asked", len(pk), "answered", len(res))
# fallbacks for what deps.dev does not know in SPDX terms
for e, n, v in pk:
    k = f"{e}:{n}@{v}"; l = res.get(k, {}).get("lic", [])
    if l and all(rank(x) != "unknown" for x in l): continue
    try:
        if e == "cargo":
            x = get(f"https://crates.io/api/v1/crates/{n}/{v}")["version"]["license"]; time.sleep(1)
            src = "crates.io"
        else:
            j = get(f"https://registry.npmjs.org/{n.replace('/', '%2F')}/{v}")
            x = j.get("license") or " OR ".join(z.get("type", "") for z in j.get("licenses", []))
            x = x.get("type") if isinstance(x, dict) else x; src = "registry.npmjs.org"
        res[k] = dict(src=src, lic=[x] if x else [], depsdev=l)
    except Exception as ex:
        res[k] = dict(src="failed: " + str(ex)[:80], lic=[], depsdev=l)
for k, url in git.items():
    repo = url.split("git+")[-1].split("?")[0].split("#")[0].replace("https://", "").removesuffix(".git")
    key = f"{k[0]}:{k[1]}@{k[2]}"
    try:
        j = get("https://api.deps.dev/v3/projects/" + urllib.parse.quote(repo, safe=""))
        res[key] = dict(src="deps.dev project " + repo, lic=[j["license"]] if j.get("license") else [])
    except Exception as ex:
        res[key] = dict(src="failed: " + repo + " " + str(ex)[:60], lic=[])
json.dump(dict(fetched=datetime.date.today().isoformat(), packages=dict(sorted(res.items()))), open("licences.json", "w"), indent=0)
