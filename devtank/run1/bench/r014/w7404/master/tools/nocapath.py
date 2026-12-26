"""PYTHONPATH for the pinned NOCA agent from the read-only uv cache. Prints it; installs nothing."""
import glob, os, re
want = {}
for d in glob.glob("/root/.cache/uv/archive-v0/*/*.dist-info"):
    name, ver = os.path.basename(d)[:-10].rsplit("-", 1)
    key = lambda v: [int(x) for x in re.findall(r"\d+", v)]
    name = name.lower()
    if name not in want or key(ver) > key(want[name][0]) or (name.startswith("pydantic_ai") and ver == "2.54.0"):
        if name.startswith("pydantic_ai") and want.get(name, ("",))[0] == "2.54.0":
            continue
        want[name] = (ver, os.path.dirname(d))
import sys
have = ("pydantic", "pydantic_core", "httpx2")   # already in the interpreter
print(os.pathsep.join(["/tmp/claude-0/s/810509977660/bench/NOCA/agent/src"] +
      [p for n, (v, p) in sorted(want.items()) if n not in have]))
