"""python3 master.py IN_MASTER.md OUT_MASTER.md : put the transitive-licence result into section 4 (3 edits, nothing else)."""
import sys, re, pathlib
W = pathlib.Path(__file__).resolve().parent; B = pathlib.Path("/tmp/claude-0/s/810509977660/bench")
def line(f, pat): return next(i for i, l in enumerate(f.read_text(errors="replace").split("\n"), 1) if re.search(pat, l))
P = "run1:bench/r005/wd40c/"
mp = f"NOCA/controllers/scripts/stage_package.py:{line(B / 'NOCA/controllers/scripts/stage_package.py', 'mouseinfo')}"
rl = f"NOCA/agent/compliance/COPYLEFT_USAGE.md:{line(B / 'NOCA/agent/compliance/COPYLEFT_USAGE.md', r'libreadline8t64')}"
ar = f"NOCA/third_party/inventories/controllers/FULL_RELEASE_REVIEW.md:{line(B / 'NOCA/third_party/inventories/controllers/FULL_RELEASE_REVIEW.md', 'outbound terms')}"
es = f"{P}upstream/espeak-ng.COPYING.head:1, {P}upstream/sherpa-onnx-sys-1.13.4.build.rs:{line(W / 'upstream/sherpa-onnx-sys-1.13.4.build.rs', r'^    .espeak-ng')}"
mpl = f"{P}licence_evidence.tsv:{line(W / 'licence_evidence.tsv', r'[|]MPL-2.0[|]')}"
s = pathlib.Path(sys.argv[1]).read_text()
def sub(pat, new):
    global s
    s, n = re.subn(pat, lambda m: new, s, count=1, flags=re.M)
    assert n == 1, "anchor not found: " + pat
sub(r"^- No, because of the Redis image.*$",
    "- No. Two rows block the stock bundle: the Redis image in Buzz's compose file, and NOCA's service archives, whose outbound terms NOCA says are not established. "
    f"The 7.2 override clears the first only, so the count is 2 stock and 1 with the override. [lic: upstream/redis-7.2.COPYING:4, {ar}]")
sub(r"^Not scanned: Rust, Go, npm.*$",
    f"""Scanned in round 5: every package in the 10 Cargo, npm, and pnpm lock files of AgentVerse, Buzz, and Tauri: 4662 distinct, 2831 shipped (bench/r005/wd40c/transitive.tsv). Licences come from public registry records, and five from the package's own licence file. No package is in the strong, network, or restricted class, and none is left unknown.
- 42 shipped packages carry weak copyleft terms, mainly MPL: keep notices and offer source of changed files. [lic: {mpl}]
- NOCA's controller bundle holds MouseInfo, GPL-3.0-or-later. [lic: {mp}]
- NOCA's agent image holds GNU Readline, GPL-3.0-or-later. [lic: {rl}]
- Native code hides behind crate labels: buzz-voice builds sherpa-onnx, which links espeak-ng (GPL-3.0) statically by default. No Buzz crate depends on buzz-voice, and AURORA must not link it. [lic: {es}]

Not scanned: Go modules, Python trees, NOCA and OpenShell lock files, native code fetched by other sys crates, other Store apps, base images, and WebKitGTK under Tauri on Linux.""")
sub(r"^Result: stock: BLOCKED=.*$", "Result: stock: BLOCKED=2 on 68 rows; override: BLOCKED=1 on 68 rows (bench/r005/wd40c/run.out).")
pathlib.Path(sys.argv[2]).write_text(s)
