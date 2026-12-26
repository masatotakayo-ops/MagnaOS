"""E0011 gate with the rows its bill of materials lacked. Two runs: Buzz's stock files, then AURORA's override."""
import json, pathlib, sys, contextlib
W = pathlib.Path(__file__).resolve().parent
G = W.parent.parent / "r002/w2fc2"
sys.path.insert(0, str(G)); sys.dont_write_bytecode = True
import licence_gate as g
old = g.klass
g.klass = lambda t: "restricted" if t == "LicenseRef-RSALv2" else old(t)
base = json.load(open(G / "bom.json"))
for r in base:
    if not r["evidence"].startswith("/"): r["evidence"] = str(G / r["evidence"])
B = "/tmp/claude-0/s/810509977660/bench/buzz/"
def row(n, lic, ev, pat, mode="service"):
    return dict(name=n, licence=lic, mode=mode, distributed=True, modified=False, evidence=str(ev), pattern=pat)
U = W / "upstream"
common = [row("buzz-silo", "AGPL-3.0", U / "silo.LICENSE", "AFFERO GENERAL PUBLIC"),
          row("silero-vad-weights", "MIT", U / "silero-vad.LICENSE", "MIT License", "linked")]
stock = [row("buzz-redis-compose-7.4", "LicenseRef-RSALv2 OR SSPL-1.0", U / "redis-7.4.LICENSE.txt", "version 7.4"),
         row("buzz-redis-chart-8.8", "LicenseRef-RSALv2 OR SSPL-1.0 OR AGPL-3.0", U / "redis-8.8.0.LICENSE.txt", "tri-licensing")]
fixed = [row("buzz-redis-override-7.2", "BSD-3-Clause", U / "redis-7.2.COPYING", "Redistribution and use")]
for name, extra in (("stock", stock), ("aurora-override", fixed)):
    p = W / f"bom_{name}.json"; p.write_text(json.dumps(base + common + extra, indent=1))
    print(f"## {name}: {len(base + common + extra)} rows"); rc = g.main(str(p)); print("exit", rc)
digest = {t: json.load(open(U / f"redis-tag-{t}.json"))["digest"] for t in ("7-alpine", "7.4-alpine", "7.2-alpine")}
print("redis:7-alpine == 7.4-alpine:", digest["7-alpine"] == digest["7.4-alpine"], digest["7-alpine"])
