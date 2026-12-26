"""Host side. python3 probe.py <tree> <project>: tries both effects WITHOUT an approval, then approves,
and counts in the components' own stores: Buzz's PostgreSQL and the signed Ledger file."""
import json, subprocess, sys
tree, proj = sys.argv[1], sys.argv[2]
DC = ["docker", "compose", "-p", proj, "-f", tree + "/deploy/compose.yaml", "--env-file", tree + "/deploy/.env"]
def run(*a, stdin=None):
    r = subprocess.run(DC + list(a), input=stdin, capture_output=True, text=True, timeout=120)
    if r.returncode:
        raise SystemExit("command failed: %s\n%s" % (a, r.stderr[-800:]))
    return r.stdout.strip()
def sql(q):
    return run("exec", "-T", "postgres", "psql", "-U", "buzz", "-d", "buzz", "-tAc", q)
def relay():
    return "channels=%s members=%s create_or_member_events=%s" % (sql("select count(*) from channels"),
        sql("select count(*) from channel_members"), sql("select count(*) from events where kind in (9007,9000)"))
def ledger():
    out = run("exec", "-T", "slice", "cat", "/data/plant/ledger.jsonl")
    es = [json.loads(x) for x in out.splitlines()]
    es = [e.get("event", e) for e in es]
    c = lambda t, **d: sum(e.get("type") == t and all(e.get("data", {}).get(k) == v for k, v in d.items()) for e in es)
    return "needed=%d done=%d setup_group=%d set_budget=%d budget_set=%d" % (c("decision.needed"), c("decision.done"),
        c("admin.action", cat="aurora", act="setup_group"), c("admin.action", cat="aurora", act="set_budget"),
        c("admin.action", cat="budget", act="set"))
PRE = '''import json, os, sys
sys.path[:0] = ["/app", "/app/deploy/staging"]
os.environ["PW"] = [x for x in open("/app/deploy/.env").read().split() if x.startswith("STAGING_PASSWORD=")][0].split("=", 1)[1]
from live_check import call, state, say, story
def dec(i, who, how="approve"):
    return call("/decide", who, {"id": i, "decision": how, "desktop": "plant"})
'''
def inside(code):
    return run("exec", "-T", "-e", "PYTHONDONTWRITEBYTECODE=1", "slice", "python", "-", stdin=PRE + code)
def report(label):
    print("%-44s relay[%s] plant_ledger[%s]" % (label, relay(), ledger()))

report("1 fresh stack, nobody approved anything")
print(inside('''
st = state("plant", "ada")
print("open items:", {i: d["title"] for i, d in st["decide"].items()})
for i in st["open"]:
    print("lena (member) approves", i, dec(i, "lena"))
    print("pete (finance member) approves", i, dec(i, "pete"))
print("lena asks budget 0:", call("/budget", "lena", {"amount": 0, "desktop": "plant"}))
print("admin asks budget 0:", call("/budget", "ada", {"amount": 0, "desktop": "plant"}))
'''))
report("2 after unapproved attempts")
print(inside('''
print("lena asks for work:", say("plant", story["plant"]["request"])[0])
st = state("plant")
start = next(i for i, d in st["decide"].items() if d["title"].startswith("Start the worker"))
code, out = dec(start, "lena")
print("job start while the budget 0 is unapproved:", code, out.get("error", "started"))
'''))
print(inside('''
st = state("plant", "ada")
admin_items = {i: d["title"] for i, d in st["decide"].items() if not d["title"].startswith(("Start", "Send", "Worker", "Held"))}
for i, title in sorted(admin_items.items()):
    print("admin approves %s (%s): %s" % (i, title, dec(i, "ada")[0]))
    print("admin approves %s again: %s" % (i, dec(i, "ada")))
for i in state("plant", "ada")["open"]:
    dec(i, "ada", "deny")
'''))
report("3 after one approval each")
print(inside('''
say("plant", story["plant"]["request"])
st = state("plant")
if st["open"]:
    code, out = dec(st["open"][0], "lena")
    print("job start after the budget 0:", code, out.get("error", "started"))
'''))
