"""The Settings and Admin center Arabic lists: a door that gains a refusal with no Arabic line turns this red."""
import ast, json, os, shutil, subprocess
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "aurora_slice")
DOORS = ("aurora_slice/admin.py", "aurora_slice/settings_api.py", "aurora_slice/desktops.py",
         "aurora_contracts/permissions.py", "aurora_contracts/settings.py", "aurora_contracts/gate.py")
# refusals of these files that the two windows cannot reach: files, undo, connected parts, rule making, data labels
UNREACHED = ("unknown classification", "no connection to", "name the desktop", "not your desktop", "does not hold the locked",
             "only an admin locks", "only an admin unlocks", "not locked", "unknown source", "only its owner undoes",
             "changed since", "is a time of day")

def refusals():
    for rel in DOORS:
        for n in ast.walk(ast.parse(open(os.path.join(ROOT, rel), encoding="utf-8").read())):
            if isinstance(n, ast.Call) and getattr(n.func, "attr", getattr(n.func, "id", "")) == "Refused" and n.args:
                a = n.args[0]
                if isinstance(a, ast.BinOp):
                    a = a.left
                if isinstance(a, ast.Constant) and isinstance(a.value, str) and not a.value.startswith(UNREACHED) \
                        and not any(u in a.value for u in UNREACHED):
                    fill = {"role %s may not %s": ("Viewer", "access"), "%s is between %s and %s": ("aur.warn", 50, 95)}
                    n_args = a.value.count("%s")
                    yield a.value % fill.get(a.value, ("x",) * n_args) if n_args else a.value

def looked(strings):
    js = ("global.window={};global.document={createElement:()=>({}),head:{appendChild(){}}};require(%s);"
          "const {D,P}=window.AURORA_AR[0];console.log(JSON.stringify(%s.map(t=>{if(Object.hasOwn(D,t))return D[t];"
          "for(const [re,fn] of P){const m=t.match(re);if(m)return fn(m);}return t;})))"
          % (json.dumps(os.path.join(SRC, "arabic_admin.js")), json.dumps(strings)))
    return json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)

@pytest.mark.skipif(not shutil.which("node"), reason="node is not installed")
def test_every_refusal_of_the_two_windows_has_arabic():
    asked = sorted(set(refusals())) + ["Keycloak answered 500 to GET /users?max=200", "<urlopen error timed out>"]
    asked += ["Refused: " + a for a in asked]
    assert len(asked) > 60
    left = [a for a, got in zip(asked, looked(asked)) if not any("\u0600" <= c <= "\u06ff" for c in got)]
    assert not left

def test_role_options_keep_an_english_value():
    """The translator changes option words. With no value attribute the Arabic word would be sent to /admin/role."""
    s = open(os.path.join(SRC, "admin_screen.js"), encoding="utf-8").read()
    assert '<option value="${r}">${r}</option>' in s
