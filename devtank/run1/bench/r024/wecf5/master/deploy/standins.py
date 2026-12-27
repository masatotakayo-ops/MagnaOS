#!/usr/bin/env python3
"""Does the stand-in register cover every stand-in in the code?  standins.py MASTER REGISTER.json
[--arch architecture.md] [--strict] [--markdown OUT]. Exit 1: register incomplete (--strict: or a gap).
Reads source with ast; imports nothing from MASTER."""
import ast, json, pathlib, re, sys

def symbols(path):
    return {n.name for n in ast.parse(path.read_text()).body if isinstance(n, (ast.ClassDef, ast.FunctionDef))}

def discover(m):
    mocked, modules, classes = [], set(), set()
    files = sorted((m / "aurora_slice").glob("*.py")) + sorted((m / "tests").glob("mock_*.py"))
    for f in files:
        rel, tree = str(f.relative_to(m)), ast.parse(f.read_text())
        if re.search(r"MOCK|[Ss]tand-in (for|OpenShell)", f.read_text()) or f.name.startswith("mock_"):
            modules.add(rel)
        for n in ast.walk(tree):
            if isinstance(n, ast.ClassDef) and (n.name.startswith("Mock") or (ast.get_docstring(n) or "").startswith("MOCK")):
                classes.add("%s:%s" % (rel, n.name))
            if isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "MOCKED" for t in n.targets):
                mocked = list(ast.literal_eval(n.value))
    return mocked, modules, classes

def used_by_slice(m, adapter):
    """A product module of the slice imports the symbol, or defines it."""
    path, _, sym = adapter.partition(":")
    if path.startswith("aurora_slice/"):
        return True
    dotted, mod = path[:-3].replace("/", "."), path.split("/")[-1][:-3]
    for f in (m / "aurora_slice").glob("*.py"):
        for n in ast.walk(ast.parse(f.read_text())):
            if isinstance(n, ast.ImportFrom) and n.module == dotted and sym in [a.name for a in n.names]:
                return True
            if isinstance(n, ast.ImportFrom) and n.module == "aurora_contracts" and mod in [a.name for a in n.names] \
                    and re.search(r"\b%s\.%s\b" % (mod, sym), f.read_text()):
                return True
    return False

def main(argv):
    m, reg = pathlib.Path(argv[0]), json.loads(pathlib.Path(argv[1]).read_text())
    opt = lambda k: argv[argv.index(k) + 1] if k in argv else None
    rows, bad, gaps = reg.get("rows", []), [], []
    mocked, modules, classes = discover(m)
    code = {c for r in rows for c in r["code"]}
    for label, found in (("MOCKED lines", mocked), ("mock modules", modules), ("mock classes", classes), ("rows", rows)):
        if not found:
            bad.append("nothing compared: 0 %s" % label)          # an empty list must not pass
    for line in mocked:
        if not any(r["mocked"] and line.startswith(r["mocked"]) for r in rows):
            bad.append("MOCKED line with no row: " + line)
    for r in rows:
        if r["mocked"] and not any(line.startswith(r["mocked"]) for line in mocked):
            bad.append("%s: its MOCKED line is gone" % r["id"])
    bad += ["mock module with no row: " + x for x in sorted(modules - {c.split(":")[0] for c in code} - {"aurora_slice/__main__.py"})]
    bad += ["mock class with no row: " + x for x in sorted(classes - code)]
    for r in rows:
        for ref in r["code"] + ([r["adapter"]] if r["adapter"] else []):
            path, _, sym = ref.partition(":")
            if not (m / path).is_file() or (sym and sym not in symbols(m / path)):
                bad.append("%s: no such code %s" % (r["id"], ref))
        for k in ("step", "check", "by", "blocker"):
            if not r["replace"].get(k, "").strip():
                bad.append("%s: replacement %s is blank" % (r["id"], k))
        if not r["adapter"]:
            gaps.append("%s: NO ADAPTER" % r["id"])
        elif (m / r["adapter"].split(":")[0]).is_file() and not used_by_slice(m, r["adapter"]):
            gaps.append("%s: adapter %s is not called by the slice" % (r["id"], r["adapter"]))
    for need in ("noca-worker", "agentverse-projects", "cloud-model"):
        if need not in [r["id"] for r in rows]:
            bad.append("required row missing: " + need)
    if opt("--arch"):
        text = pathlib.Path(opt("--arch")).read_text()
        table = text.split("## Adopted components and licences")[1].split("What AURORA writes itself")[0]
        cells = [c.strip() for c in table.split("\n | ")]
        names = [cells[i].split("\n")[-1].strip() for i in range(3, len(cells) - 1, 3)]
        names = [n for n in names if n]
        have = {r["component"] for r in rows} | set(reg.get("not_connected", {}))
        if not names:
            bad.append("nothing compared: 0 components read from the architecture")
        bad += ["architecture component with no row: " + n for n in names if n not in have]
        print("components read:", len(names))
    if opt("--markdown"):
        out = ["# Stand-ins and how each is replaced", "",
               "| Stand-in for | Stand-in now | Adapter | Replacement | Check | By | Blocker |", "|" + "---|" * 7]
        for r in rows:
            p = r["replace"]
            out.append("| %s |" % " | ".join([r["stands_for"], r["standin"], r["adapter"] or "**none yet**", p["step"], p["check"], p["by"], p["blocker"]]))
        out += ["", "## Adopted parts with nothing connected in the slice", ""]
        out += ["- %s: %s" % (k, v or "no adapter") for k, v in reg["not_connected"].items()]
        pathlib.Path(opt("--markdown")).write_text("\n".join(out) + "\n")
    for x in bad: print("FAIL", x)
    for x in gaps: print("GAP ", x)
    print("compared: %d MOCKED lines, %d mock modules, %d mock classes, %d rows; %d failures, %d gaps"
          % (len(mocked), len(modules), len(classes), len(rows), len(bad), len(gaps)))
    return 1 if bad or ("--strict" in argv and gaps) else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
