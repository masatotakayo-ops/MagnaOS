#!/usr/bin/env python3
"""Plant one defect at a time in a copy of the specs; each must make l3check fail."""
import sys, shutil, subprocess, tempfile, pathlib, re
H = pathlib.Path(__file__).resolve().parent
specs, matrix = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2]
def sub(f, a, b):
    def go(d):
        p = d / f; s = p.read_text(); n = re.sub(a, b, s, count=1, flags=re.M); assert n != s, (f, a); p.write_text(n)
    return go
def clone(d): 
    for n in ("spec.md",): 
        s = (d / "files" / n).read_text(); t = (d / "terminal" / n).read_text()
        fr = lambda x: re.search(r"### Functional Requirements\n\n.*?\n\n## Success", x, re.S).group(0)
        new = fr(s).replace("Files across projects", "Terminal in project tools")
        (d / "terminal" / n).write_text(t.replace(fr(t), new))
def stub(d):  # package lacking one adapter
    p = d / "_pkg/aurora_contracts/adapters"; p.mkdir(parents=True)
    for m in "job events settings permissions".split(): (p.parent / f"{m}.py").write_text("")
    for m in "agentverse noca openshell freefall skyfall hover buzz livekit tauri".split(): (p / f"{m}.py").write_text("")
PLANTS = {
 "file removed": lambda d: (d / "wall/tasks.md").unlink(),
 "empty template copied": lambda d: shutil.copy(H.parents[3] / "skill/skills/devtank-cell-swarm/vendor/spec-kit/templates/plan-template.md", d / "gate/plan.md"),
 "contract line removed": sub("decide/plan.md", r"^\*\*Contracts\*\*:.*$", ""),
 "invented contract": sub("ask/plan.md", r"aurora_contracts\.job", "aurora_contracts.magic"),
 "adapter dropped against matrix": sub("meetings/plan.md", r", `aurora_contracts\.adapters\.livekit`", ""),
 "section removed": sub("store/spec.md", r"^## Success Criteria.*$", ""),
 "test task removed": sub("files/tasks.md", r"^- \[ \] T002 .*\n", ""),
 "gap task removed": sub("settings/tasks.md", r"(^- \[ \] T\d+ \[US1\] Close the gap.*\n)+", ""),
 "duplicate task id": sub("files/tasks.md", r"T003", "T002"),
 "copied requirements": clone,
 "em dash": sub("people/spec.md", r"A person", "A person \u2014"),
 "slash": sub("people/spec.md", r"A person", "A person and/or agent"),
 "missing adapter module": stub,
}
def check(d, extra=()):
    r = subprocess.run([sys.executable, str(H / "l3check.py"), str(d), "--matrix", matrix, *extra], capture_output=True, text=True)
    return r.returncode, r.stdout.splitlines()
rc, base = check(specs)
assert rc == 0, "baseline must be clean, else a plant proves nothing: " + base[-1]
caught = 0
for name, go in PLANTS.items():
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t) / "specs"; shutil.copytree(specs, d); go(d)
        rc, out = check(d, ("--package", str(d / "_pkg")) if name == "missing adapter module" else ())
        hit = rc == 1; caught += hit
        print("CAUGHT" if hit else "MISSED", name, "|", out[0][:110])
print(f"{caught}/{len(PLANTS)} plants caught")
sys.exit(caught != len(PLANTS))
