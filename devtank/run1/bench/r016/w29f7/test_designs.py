"""L1: every service and adapter the architecture names has a design.md that holds up against the code."""
import ast, json, os, re
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCH = os.environ.get("AURORA_ARCH") or os.path.join(ROOT, "spec", "architecture.md")
ROWS = [l.split("|", 2) for l in open(os.path.join(ROOT, "specs", "DESIGNS.txt")).read().splitlines()]
IDS = [r[0] for r in ROWS]
# Written here, apart from the generator, from the architecture document's own headings and component table.
NAMED = ("ledger decide autonomy budgets gate operability evolve settings admincenter wizard "
         "adapter-agentverse adapter-noca adapter-openshell adapter-freefall adapter-hover adapter-nemo "
         "adapter-buzz adapter-livekit adapter-keycloak adapter-tauri adapter-skyfall adapter-teams "
         "adapter-zoom adapter-webex").split()

def doc(i):
    return open(os.path.join(ROOT, "specs", i, "design.md")).read()

def section(text, name):
    m = re.search(r"^## %s\n(.*?)(?=^## |\Z)" % re.escape(name), text, re.M | re.S)
    return m.group(1).strip() if m else ""

def test_named_parts_are_listed():
    assert set(NAMED) <= set(IDS)

def test_every_adapter_module_has_a_design():
    mods = [f[:-3] for f in os.listdir(os.path.join(ROOT, "aurora_contracts", "adapters")) if f.endswith(".py")]
    code = "".join(doc(i) for i in IDS)
    assert [m for m in mods if m not in ("__init__", "base") and "aurora_contracts/adapters/%s.py" % m not in code] == []

def test_every_feature_is_in_a_design():
    feats = json.load(open(os.path.join(ROOT, "spec", "features.json")))
    feats = feats if isinstance(feats, list) else feats["features"]
    covered = set()
    for i in IDS:
        covered |= set(re.search(r"\*\*Features\*\*: (.*)", doc(i)).group(1).split(", "))
    assert {f["id"] for f in feats} - covered == set()

@pytest.mark.parametrize("i,kind,phrase", ROWS, ids=IDS)
def test_design(i, kind, phrase):
    t = doc(i)
    arch = open(ARCH).read()
    assert phrase in arch or phrase.lstrip("#| ") in arch, "not named in the architecture document"
    for name in ("Summary", "Technical Context", "Constitution Check", "Interfaces", "Data",
                 "Failure Modes", "Cost", "Test Plan", "Project Structure", "Complexity Tracking"):
        assert section(t, name), name
    assert not re.search(r"\[(FEATURE|DATE|e\.g\.|REMOVE)|NEEDS CLARIFICATION", t)
    fails = re.findall(r"^\| (\d+) \|", section(t, "Failure Modes"), re.M)
    plan = re.findall(r"^\| (\d+) \|", section(t, "Test Plan"), re.M)
    assert len(fails) >= 3 and plan == fails, "each failure needs its check"
    assert re.search(r"Build: about \d+ lines", section(t, "Cost")) and "Run:" in section(t, "Cost")
    iface = section(t, "Interfaces")
    assert "### To build" in iface or "### Built" in iface
    for path, line, name in re.findall(r"`([\w/]+\.py):(\d+)` `(\w+)`", iface):
        node = [n for n in ast.parse(open(os.path.join(ROOT, path)).read()).body if getattr(n, "name", "") == name]
        assert node and node[0].lineno == int(line), "%s:%s %s is stale" % (path, line, name)
    ops = re.findall(r"^\| (\w+) \| (read|write|send|delete|pay|access|outside_write) \|", iface, re.M)
    if ops:
        from aurora_contracts import adapters
        from aurora_slice.mail import Mail
        from aurora_slice.desk import Desk
        classes = {c.__name__.lower(): c for c in adapters.ALL + (Mail, Desk)}
        cls = classes[i.split("-", 1)[1]]
        assert ops == [(o.name, o.effect) for o in cls.ops], "operation table differs from the class"
    for f in re.findall(r"`tests/(test_\w+\.py)`", section(t, "Test Plan")):
        assert os.path.exists(os.path.join(ROOT, "tests", f)), f
