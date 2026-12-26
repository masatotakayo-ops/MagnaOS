p='master/tools/make_designs.py'; s=open(p).read()
def sub(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
sub('from test_designs import symbol\n','from test_designs import symbol\nsys.path.insert(0, os.path.join(ROOT, "tools"))\nfrom detections import D as DETECT\n')
sub('rows.append("| %s | %s | `%s` |" % (mode, what, test))','rows.append("| %s | %s | %s | `%s` |" % (mode, what, DETECT[slug][test.replace("todo test_", "")], test))')
sub('"| What breaks | What AURORA does | Test |", "|---|---|---|"','"| What breaks | What AURORA does | Detected by | Test |", "|---|---|---|---|"')
open(p,'w').write(s)

p='master/tests/test_designs.py'; s=open(p).read()
sub('def check(slug, doc):', r'''WHO = ("caller", "approver", "owner", "admin", "operator", "developer")

def source(path, name):
    """The text of one def or class, or None."""
    full = os.path.join(ROOT, path)
    if not os.path.isfile(full):
        return None
    with open(full) as f:
        text = f.read()
    body, node = ast.parse(text).body, None
    for part in name.split("."):
        node = next((n for n in body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == part), None)
        if node is None:
            return None
        body = node.body
    return ast.get_source_segment(text, node)

def detection(cell):
    """Why this 'Detected by' cell does not name a signal and its reader, or None."""
    m = re.fullmatch(r"(now|build|to build): (\w+) `([^`]+)`(?: in `([^`]+)`)?; seen by: (\w+)", cell)
    if not m:
        return "no detection named"
    state, kind, ref, at, who = m.groups()
    if who not in WHO:
        return "unknown reader %s" % who
    if state == "to build":
        return None if kind in ("event", "health", "check", "alarm", "refusal") else "unknown kind %s" % kind
    if state == "build":
        return None if kind == "check" and has_test(ref) else "no such build check %s" % ref
    if kind == "health":
        with open(os.path.join(ROOT, "deploy", "compose.yaml")) as f:
            svc = re.search(r"^  %s:\n((?:    .*\n|\s*\n)+)" % re.escape(ref), f.read(), re.M)
        return None if svc and "healthcheck:" in svc[1] else "no health check for %s" % ref
    if kind not in ("event", "refusal", "start"):
        return "unknown kind %s" % kind
    path, _, name = (at or ref).partition(":")
    src = source(path, name)
    if src is None:
        return "no such code %s:%s" % (path, name)
    if kind != "event":
        return None if re.search(r"raise|\.check\(|\.build\(|validate|pass_through|load\(", src) else "%s refuses nothing" % name
    with open(os.path.join(ROOT, "aurora_contracts", "data", "events.json")) as f:
        if '"%s"' % ref not in f.read():
            return "event %s is not in the catalog" % ref
    return None if '"%s"' % ref in src else "%s does not emit %s" % (name, ref)

def check(slug, doc):''')
sub('''    for r in rows:
        ref =''','''    for r in rows:
        cells = [c.strip() for c in r.strip("|").split("|")]
        why = detection(cells[2]) if len(cells) == 4 else "no detection column"
        if why:
            out.append("%s: failure mode '%s': %s" % (slug, cells[0], why))
        ref =''')
sub('"| x | y | `todo test_nowhere` |"', '"| x | y | to build: event `a.b`; seen by: admin | `todo test_nowhere` |"')
sub('''        "cost counts": re.sub''','''        "no detection named": d.replace(row, "| x | y |  | %s |" % row.strip("|").split("|")[-1].strip()),
        "no detection column": d.replace(row, "| x | y | %s |" % row.strip("|").split("|")[-1].strip()),
        "does not emit": d.replace(row, "| x | y | now: event `budget.warn` in `aurora_slice/ledger.py:WorkLedger.emit`; seen by: admin | %s |" % row.strip("|").split("|")[-1].strip()),
        "not in the catalog": d.replace(row, "| x | y | now: event `a.b` in `aurora_slice/ledger.py:WorkLedger.emit`; seen by: admin | %s |" % row.strip("|").split("|")[-1].strip()),
        "no health check": d.replace(row, "| x | y | now: health `nothing`; seen by: operator | %s |" % row.strip("|").split("|")[-1].strip()),
        "cost counts": re.sub''')
open(p,'w').write(s)
