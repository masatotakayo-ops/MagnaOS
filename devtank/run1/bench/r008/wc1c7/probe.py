"""Four defects, asked of a master's Settings. Usage: python3 -I -B probe.py MASTER_DIR"""
import sys; sys.path.insert(0, sys.argv[1])
from aurora_contracts import events, permissions as perm
from aurora_contracts.settings import CATALOG, Settings
o = perm.Principal("olga", "Owner", clearance="restricted")
class Part:
    def __init__(s): s.held = {}
    def __call__(s, k, v): s.held[k] = v          # old write shape
    def read(s, k, w): return s.held.get((k, w), s.held.get(k))
    def write(s, k, v, w): s.held[(k, w)] = v
def new(): p = Part(); return Settings(events.Ledger(*events.hmac_keys()), {x: p for x in ("Keycloak","AgentVerse","Buzz","Freefall","Skyfall","LiveKit","NOCA","Tauri")}), p
def refused(f):
    try: f(); return False
    except perm.Refused: return True
bad = {bool: "on", int: "5", float: "5", str: 12345}
n = 0
for k, s in CATALOG.items():
    st, _ = new(); n += refused(lambda: st.set(k, o, bad[type(s["default"])], "plant"))
print("wrong-typed values refused: %d of %d" % (n, len(CATALOG)))
st, p = new(); st.set("me.name", o, "Olga")
for key in list(p.held): p.held[key] = "changed in Keycloak"
print("get() after the part changed:", repr(st.get("me.name", o)))
st, p = new(); st.set("me.name", o, "a"); i = st.set("me.name", o, "b")
for key in list(p.held): p.held[key] = "z"
print("undo over an outside change refused:", refused(lambda: st.undo(i, o)))
st, _ = new(); print("aur.gate=False refused:", refused(lambda: st.set("aur.gate", o, False)))
