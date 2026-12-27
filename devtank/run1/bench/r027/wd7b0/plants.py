"""Plant each break on a copy of admin.py and name the tests that turn red. python3 -B plants.py (from wd7b0)."""
import os, shutil, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__))
PLANTS = {
 "door off (token only, as E0130)": ('raise perm.Refused("your role changed: sign in again")', 'pass'),
 "no skew margin": ('r["at"] + SKEW', 'r["at"]'),
 "record not saved to the Ledger": ('self.top.ledger.commit("aurora", "role " + uid)', 'pass'),
 "delegated admin allowed": ('if p.kind != "person" or p.role not in BOSSES:', 'if p.kind != "person":'),
 "Owner row offered": ('or user["role"] == "Owner":', ':'),
 "demoted asker keeps the request": ('asker["role"] not in BOSSES or ', ''),
 "second person ignored": ('and perm.may_approve(_there(approver), item["by"].id, "access", PLACE))', ')'),
    "people by Keycloak subject, not name": ('names.get(u["id"], u["id"])', 'u["id"]'),
    "set_role by name, not subject": ('self.kc.set_role(u["sub"], x["role"])', 'self.kc.set_role(x["user"], x["role"])'),
    "roster keeps the old role": ('dict(r, role=self.record[r["sub"]]["role"])', 'r'),
}
bad = 0
for name, (a, b) in PLANTS.items():
    d = tempfile.mkdtemp()
    shutil.copytree(os.path.join(here, "master"), d, dirs_exist_ok=True)
    p = os.path.join(d, "aurora_slice", "admin.py"); s = open(p).read()
    assert s.count(a) == 1, name
    open(p, "w").write(s.replace(a, b))
    out = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_admin.py"], cwd=d, capture_output=True, text=True).stdout
    red = sorted({l.split("::")[1].split()[0] for l in out.splitlines() if l.startswith("FAILED")})
    bad += not red
    print("%-36s %s %s" % (name, "RED" if red else "GREEN (blind)", ", ".join(red)))
    shutil.rmtree(d)
print("plants:", len(PLANTS), "blind:", bad)
