"""Planted defects. The unplanted copy must reproduce the real gate count first, then each plant must move it as stated."""
import json, os, pathlib, shutil, subprocess, sys, tempfile, re
W = pathlib.Path(__file__).resolve().parent; ROOT = pathlib.Path(sys.argv[1])
REG = 'source = "registry+https://github.com/rust-lang/crates.io-index"\n'
def run(mutate, lic=None, upstream=None):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); r = t / "root"; r.mkdir()
        for d in ("AgentVerse-OS", "buzz", "tauri", "NOCA"):
            subprocess.run(["cp", "-rs", str(ROOT / d), str(r / d)], check=True)
        def edit(rel, f):
            p = r / rel; s = p.read_text(); p.unlink(); n = f(s); assert n != s, "plant did not apply: " + rel; p.write_text(n)
        mutate(edit)
        c = json.load(open(W / "licences.json"))
        for k, v in (lic or {}).items(): c["packages"][k] = dict(src="plant", lic=[v])
        (t / "lic.json").write_text(json.dumps(c))
        env = dict(os.environ, LICENCES=str(t / "lic.json"), **({"UPSTREAM": str(t)} if upstream else {}))
        o = subprocess.run([sys.executable, "-B", str(W / "scan.py"), str(r), str(t)], env=env, capture_output=True, text=True, check=True).stdout
        return int(re.search(r"gate override: \d+ rows, BLOCKED=(\d+)", o).group(1)), o
def tauri_dep(section):
    def m(edit):
        edit("tauri/Cargo.lock", lambda s: s.replace('name = "tauri"\nversion', 'name = "tauri"\nversion', 1).replace(
            re.search(r'name = "tauri"\nversion = "[^"]+"\ndependencies = \[\n', s).group(0),
            re.search(r'name = "tauri"\nversion = "[^"]+"\ndependencies = \[\n', s).group(0) + ' "zz-evil",\n')
            + f'\n[[package]]\nname = "zz-evil"\nversion = "1.0.0"\n{REG}')
        edit("tauri/crates/tauri/Cargo.toml", lambda s: s.replace(f"[{section}]\n", f'[{section}]\nzz-evil = "1"\n', 1))
    return m
def npm_dep(edit):
    def f(s):
        d = json.loads(s); d["packages"]["node_modules/zz-evil"] = dict(version="1.0.0"); return json.dumps(d)
    edit("AgentVerse-OS/agents/ui/package-lock.json", f)
def pnpm_dep(edit):     # a transitive child of a shipped web dependency (react) in Buzz
    def f(s):
        k = re.search(r"\n  react-dom@[^\n]*:\n    dependencies:\n", s).group(0)
        s = s.replace(k, k + "      zz-evil: 1.0.0\n", 1)
        return s.replace("\npackages:\n", "\npackages:\n\n  zz-evil@1.0.0:\n    resolution: {integrity: x}\n", 1)
    edit("buzz/pnpm-lock.yaml", f)
base, _ = run(lambda e: None)
print("unplanted copy: BLOCKED =", base)
E = "cargo:zz-evil@1.0.0"; N = "npm:zz-evil@1.0.0"
CASES = [  # name, mutate, licences, expected blocked delta, text that must appear
  ("GPL crate in tauri's dependencies", tauri_dep("dependencies"), {E: "GPL-3.0-only"}, 1, "SHIP strong   Tauri      " + E),
  ("same crate as a dev-dependency", tauri_dep("dev-dependencies"), {E: "GPL-3.0-only"}, 0, "dev  strong   Tauri      " + E),
  ("MIT OR GPL is permissive", tauri_dep("dependencies"), {E: "MIT OR GPL-3.0-only"}, 0, None),
  ("MIT AND GPL is strong", tauri_dep("dependencies"), {E: "MIT AND GPL-3.0-only"}, 1, "SHIP strong   Tauri      " + E),
  ("SSPL deep in Buzz's web tree", pnpm_dep, {N: "SSPL-1.0"}, 1, "SHIP restricted Buzz       " + N),
  ("unrecorded package in npm lock", npm_dep, None, 1, "SHIP unknown  AgentVerse " + N),
  ("AGPL npm in a service: duty, not block", npm_dep, {N: "AGPL-3.0"}, 0, "SHIP network  AgentVerse " + N),
  ("licence file removed from upstream/", lambda e: None, None, 4, "SHIP unknown  Tauri      cargo:dlopen2@0.8.0"),
]
good = 0
for name, m, lic, delta, text in CASES:
    n, o = run(m, lic, upstream="licence file" in name)
    ok = n - base == delta and (text in o if text else "zz-evil" not in o.split("## every non-permissive")[1].split("## gate")[0])
    good += ok; print("ok  " if ok else "MISS", name, f"(delta {n - base}, expected {delta})")
print(f"PLANTS {good}/{len(CASES)}")
