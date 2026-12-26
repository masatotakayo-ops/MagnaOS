"""Does each 'now' detection actually fire when the row's own test plants the failure?
Usage: cd MASTER && python3 -B ../fire.py            (runs the cited tests under a tracer)
FIRED = the named refusal raised inside the named code, or the named event was emitted while the
named code was on the stack. A start row needs the refusal inside the named start code."""
import ast, glob, json, os, re, subprocess, sys, threading
ROOT = os.getcwd()

def rows():
    for f in sorted(glob.glob("specs/*/design.md")):
        sec = open(f).read().split("## Failure modes\n")[1].split("\n## ")[0]
        for line in [l for l in sec.splitlines() if l.startswith("|")][2:]:
            c = [x.strip() for x in line.strip("|").split("|")]
            yield f.split("/")[1], c[0], c[2], c[3].strip("`")

def parse(cell):
    m = re.fullmatch(r"(now|build|to build): (\w+) `([^`]+)`(?: in `([^`]+)`)?; seen by: (\w+)", cell)
    return m.groups()

# ---- pytest plugin half
seen = set()      # (test, "raise", path, qualname) or (test, "event", path, qualname, name)
cur = [None]
def stack(f):
    while f:
        n = f.f_code.co_filename
        if n.startswith(ROOT):
            yield os.path.relpath(n, ROOT), f.f_code.co_qualname
        f = f.f_back

def tracer(frame, event, arg):
    if not frame.f_code.co_filename.startswith(ROOT):
        return None
    if frame.f_code.co_name == "emit" and "event_type" in frame.f_locals:
        for path, q in stack(frame.f_back):
            seen.add((cur[0], "event", path, q, frame.f_locals["event_type"]))
    def local(fr, ev, a):
        if ev == "exception" and issubclass(a[0], (Exception,)) and not issubclass(a[0], (StopIteration, AttributeError, FileNotFoundError)):
            seen.add((cur[0], "raise", os.path.relpath(fr.f_code.co_filename, ROOT), fr.f_code.co_qualname))
        return local
    frame.f_trace_lines = False
    return local

class Plugin:
    def pytest_runtest_call(self, item):
        cur[0] = "%s::%s" % (os.path.basename(str(item.path)), item.originalname)
        threading.settrace(tracer); sys.settrace(tracer)
    def pytest_runtest_teardown(self, item):
        sys.settrace(None); threading.settrace(None)

def main():
    import pytest
    all_rows = list(rows())
    now = [(s, what, parse(c), t) for s, what, c, t in all_rows if c.startswith("now:")]
    traced = [r for r in now if r[2][1] != "health" and "::" in r[3]]
    ids = sorted({"tests/" + r[3] for r in traced})
    sys.path[:0] = [ROOT, os.path.join(ROOT, "tests")]
    from aurora_slice import egress
    egress._hook.__cantrace__ = True      # Python turns tracing off inside audit hooks
    rc = pytest.main(["-q", "-p", "no:cacheprovider", *ids], plugins=[Plugin()])
    fired = 0; bad = []
    for slug, what, (state, kind, ref, at, who), test in traced:
        path, name = (at or ref).split(":")
        def mine(q): return q == name or q.startswith(name + ".")
        if kind == "event":
            ok = any(k[0] == test and k[1] == "event" and k[2] == path and mine(k[3]) and k[4] == ref for k in seen)
        else:
            ok = any(k[0] == test and k[1] == "raise" and k[2] == path and mine(k[3]) for k in seen)
        fired += ok
        if not ok:
            bad.append("%s | %s | %s %s %s | %s" % (slug, what, kind, ref, at or "", test))
    print("pytest exit", rc)
    if rc == 0:
        with open("tools/fired.json", "w") as f:
            json.dump({"traced": len(traced), "fired": fired,
                       "not_fired": [b.split(" | ")[:2] for b in bad]}, f, indent=1)
    other = [r for r in now if r not in traced]
    print("now rows %d: traced %d, fired %d, not fired %d; not traced here %d" % (len(now), len(traced), fired, len(bad), len(other)))
    for b in bad: print("  FAIL", b)
    for s, what, d, t in other: print("  UNTRACED", s, "|", what, "|", d[1], d[2])
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
