"""G4 design law: a design is a contract with the architecture and with the code.
The list of services comes from the architecture document, never from the designs that exist."""
import ast, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEADINGS = ("Summary", "Technical Context", "Constitution Check", "Project Structure", "Complexity Tracking",
            "Interfaces", "Data", "Failure modes", "Cost", "Test plan")
# every "###" heading of the architecture -> the designs that answer it
SECTIONS = {
    "Work Ledger": "ledger", "Decide": "decide", "Earned autonomy": "autonomy", "Budget Economy": "budgets",
    "The safety gate": "safety-gate nemo hover", "Operability layer": "operability", "Evolve": "evolve",
    "Buzz: the team layer": "buzz", "Meetings: LiveKit": "livekit", "Teams, Zoom, and Webex": "teams zoom webex",
    "Inbox and Calendar": "inbox calendar", "Fidelity": "interface", "The event contract": "events",
    "Air-gapped mode": "airgap", "Skyfall, the offline desktop agent": "skyfall",
    "First-run wizard": "setup-wizard", "One Settings app": "settings", "Admin center": "admin-center"}
# rows of the adopted component table and the rest of the named parts
COMPONENTS = {
    "AgentVerse OS": "agentverse", "NVIDIA NOCA and OpenShell": "noca openshell", "Freefall": "freefall",
    "Hover": "hover", "NeMo Guardrails": "nemo", "Block Buzz": "buzz", "LiveKit": "livekit",
    "Keycloak": "keycloak", "Tauri": "tauri", "Store apps (978)": "operability", "Private Discuss": None}
# parts the text names without a heading: design -> words that must be in the architecture
NAMED = {"job": "## The job", "ask": "Ask", "model-gate": "model gate", "teach": "Teach by showing",
         "artifacts": "Artifacts", "search": "One index", "compliance": "Compliance.", "identity": "Signing keys.",
         "worker-port": "A small adapter translates them into AURORA events",
         "livekit-agents": "LiveKit’s agents framework", "passwords": "Passwords and Access"}

def arch():
    with open(os.path.join(ROOT, "spec", "architecture.md"), encoding="utf-8") as f:
        return f.read()

def required(text):
    """(slugs, problems) from the architecture text."""
    slugs, problems = set(), []
    for h in re.findall(r"^### (.+?)\s*$", text, re.M):
        if h not in SECTIONS:
            problems.append("architecture section without a design mapping: %s" % h)
        slugs.update(SECTIONS.get(h, "").split())
    table = text.split("## Adopted components and licences", 1)[1].split("What AURORA writes itself")[0]
    names = re.findall(r"^([^\n|]+)\n \| [^\n]*\n \| [^\n]*\n \| ?$", table, re.M)
    for n in [n for n in names if n and n != "Component"]:
        if n not in COMPONENTS:
            problems.append("adopted component without a design mapping: %s" % n)
        slugs.update((COMPONENTS.get(n) or "").split())
    for slug, words in NAMED.items():
        if words not in text:
            problems.append("named part no longer in the architecture: %s" % slug)
        slugs.add(slug)
    return slugs, problems

def symbol(path, name):
    """Signature of a def or class in a source file, read from the syntax tree, or None."""
    full = os.path.join(ROOT, path)
    if not os.path.isfile(full):
        return None
    with open(full) as f:
        body = ast.parse(f.read()).body
    node = None
    for part in name.split("."):
        node = next((n for n in body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == part), None)
        if node is None:
            return None
        body = node.body
    return "(%s)" % ast.unparse(node.args) if isinstance(node, ast.FunctionDef) else ""

def section(doc, title):
    m = re.search(r"^## %s\n(.*?)(?=^## |\Z)" % re.escape(title), doc, re.M | re.S)
    return m.group(1).strip() if m else ""

def has_test(ref):
    path, _, name = ref.partition("::")
    return symbol(os.path.join("tests", path), name) is not None

WHO = ("caller", "approver", "owner", "admin", "operator", "developer")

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

def check(slug, doc):
    out = ["%s: empty or missing section %s" % (slug, h) for h in HEADINGS if not section(doc, h)]
    if re.search(r"NEEDS CLARIFICATION|\[FEATURE\]|\[e\.g\.|REMOVE IF UNUSED|TBD", doc):
        out.append("%s: template placeholder left" % slug)
    lines = [x for x in section(doc, "Interfaces").splitlines() if x.startswith("- ")]
    if not lines:
        out.append("%s: no interface" % slug)
    for x in lines:
        built = re.match(r"- built `([^:`]+):([\w.]+)(\(.*\))?`", x)
        plan = re.match(r"- to build `([^:`]+):([\w.]+)(\(.*\))?`", x)
        if built:
            sig = symbol(built[1], built[2])
            if sig is None:
                out.append("%s: no such code: %s:%s" % (slug, built[1], built[2]))
            elif sig != (built[3] or ""):
                out.append("%s: signature drifted: %s is %s" % (slug, built[2], sig))
        elif plan:
            if symbol(plan[1], plan[2]) is not None:
                out.append("%s: planned interface already exists: %s:%s" % (slug, plan[1], plan[2]))
        else:
            out.append("%s: interface line is neither built nor to build: %s" % (slug, x))
    tests = section(doc, "Test plan")
    rows = [r for r in section(doc, "Failure modes").splitlines() if r.startswith("|")][2:]
    if len(rows) < 2:
        out.append("%s: fewer than 2 failure modes" % slug)
    for r in rows:
        cells = [c.strip() for c in r.strip("|").split("|")]
        why = detection(cells[2]) if len(cells) == 4 else "no detection column"
        if why:
            out.append("%s: failure mode '%s': %s" % (slug, cells[0], why))
        ref = r.strip("|").split("|")[-1].strip().strip("`")
        if ref.startswith("todo "):
            if "`%s`" % ref not in tests:
                out.append("%s: failure mode test not in the test plan: %s" % (slug, ref))
        elif not has_test(ref):
            out.append("%s: failure mode names a test that does not exist: %s" % (slug, ref))
    for ref in re.findall(r"`(test_\w+\.py::\w+)`", tests):
        if not has_test(ref):
            out.append("%s: test plan names a test that does not exist: %s" % (slug, ref))
    cost = section(doc, "Cost")
    counted = re.findall(r"`([^`]+\.py)` (\d+) lines", cost)
    for path, n in counted:
        full = os.path.join(ROOT, path)
        have = sum(1 for _ in open(full)) if os.path.isfile(full) else -1
        if have != int(n):
            out.append("%s: cost counts %s lines in %s, file has %d" % (slug, n, path, have))
    for word in ("Running", "To build"):
        if word not in cost:
            out.append("%s: cost lacks '%s'" % (slug, word))
    return out

def problems(root=None, text=None):
    slugs, out = required(text or arch())
    for slug in sorted(slugs):
        path = os.path.join(root or os.path.join(ROOT, "specs"), slug, "design.md")
        if not os.path.isfile(path):
            out.append("%s: no design.md" % slug)
        else:
            with open(path, encoding="utf-8") as f:
                out += check(slug, f.read())
    return out

def test_every_named_part_has_a_checked_design():
    assert problems() == []

def doc(slug="ledger"):
    with open(os.path.join(ROOT, "specs", slug, "design.md"), encoding="utf-8") as f:
        return f.read()

# one planted break per clause
def plants():
    d = doc()
    row = next(r for r in section(d, "Failure modes").splitlines()[2:] if "::" in r)
    first = next(x for x in d.splitlines() if x.startswith("- built ") and "(" in x)
    return {
        "empty or missing section Data": d.replace("## Data\n", "## Datum\n"),
        "placeholder": d + "\nNEEDS CLARIFICATION\n",
        "no such code": d.replace("- built `aurora_slice/ledger.py:WorkLedger.emit", "- built `aurora_slice/ledger.py:WorkLedger.gone"),
        "signature drifted": d.replace(first, first.replace("(self", "(self, extra", 1)),
        "already exists": d.replace("## Data\n", "- to build `aurora_slice/ledger.py:WorkLedger`\n\n## Data\n"),
        "neither built nor to build": d.replace("## Data\n", "- some call\n\n## Data\n"),
        "fewer than 2": d.replace(section(d, "Failure modes"), "\n".join(section(d, "Failure modes").splitlines()[:3])),
        "names a test that does not exist": d.replace(row, row.replace("::test_", "::test_no_")),
        "not in the test plan": d.replace(row, "| x | y | to build: event `a.b`; seen by: admin | `todo test_nowhere` |"),
        "test plan names a test": d.replace("## Test plan\n", "## Test plan\n\n`test_job.py::test_nothing`\n"),
        "no detection named": d.replace(row, "| x | y |  | %s |" % row.strip("|").split("|")[-1].strip()),
        "no detection column": d.replace(row, "| x | y | %s |" % row.strip("|").split("|")[-1].strip()),
        "does not emit": d.replace(row, "| x | y | now: event `budget.warn` in `aurora_slice/ledger.py:WorkLedger.emit`; seen by: admin | %s |" % row.strip("|").split("|")[-1].strip()),
        "not in the catalog": d.replace(row, "| x | y | now: event `a.b` in `aurora_slice/ledger.py:WorkLedger.emit`; seen by: admin | %s |" % row.strip("|").split("|")[-1].strip()),
        "no health check": d.replace(row, "| x | y | now: health `nothing`; seen by: operator | %s |" % row.strip("|").split("|")[-1].strip()),
        "cost counts": re.sub(r"` (\d+) lines", lambda m: "` %d lines" % (int(m[1]) + 1), d, count=1),
        "cost lacks 'To build'": d.replace("To build", "Later"),
    }

def test_each_clause_catches_its_plant():
    for want, broken in plants().items():
        assert any(want in p for p in check("ledger", broken)), want

def test_a_new_architecture_part_needs_a_design(tmp_path):
    more = arch().replace("### Evolve", "### Telephony\nCalls.\n\n### Evolve")
    assert any("Telephony" in p for p in problems(text=more))
    more = arch().replace("Private Discuss\n | Optional", "New Engine\n | Optional")
    assert any("New Engine" in p for p in problems(text=more))
    assert any("no design.md" in p for p in problems(root=str(tmp_path)))

def test_the_generator_reproduces_the_designs(tmp_path):
    r = subprocess.run([sys.executable, "-B", os.path.join(ROOT, "tools", "make_designs.py"), str(tmp_path)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    for slug in required(arch())[0]:
        assert (tmp_path / slug / "design.md").read_text() == doc(slug), slug
