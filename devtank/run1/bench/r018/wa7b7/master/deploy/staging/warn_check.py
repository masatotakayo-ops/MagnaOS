"""Run inside the slice service (PW = STAGING_PASSWORD). Drives the plant desktop to exactly 80 percent of its
budget and checks the warning in the signed Ledger and in what the person's interface is fed.
  python deploy/staging/warn_check.py          both jobs through the calls
  python deploy/staging/warn_check.py prep     set the budget, run the job below 80 (then a browser runs job two)
  python deploy/staging/warn_check.py after    check the Ledger after job two, then lift the budget
The budget is set from what the desktop has already spent, so it can run again on the same stack."""
import contextlib, io, json, os, shutil, sys, tempfile, urllib.error, urllib.parse, urllib.request
sys.path[:0] = ["/app", "/app/deploy/staging"]
from aurora_slice import core, ledger, verify
import keycloak

S, F, NOTE = "http://127.0.0.1:8765", "/data/plant", "/tmp/warn_check.json"
results = []

def check(name, ok, seen=""):
    results.append(ok)
    print("%s %s %s" % ("PASS" if ok else "FAIL", name, seen))

def token(user):
    form = urllib.parse.urlencode({"grant_type": "password", "client_id": "aurora",
                                   "username": user, "password": os.environ["PW"]}).encode()
    with urllib.request.urlopen(keycloak.ISSUER + "/protocol/openid-connect/token", form, timeout=10) as r:
        return json.load(r)["access_token"]

def call(path, tok, body=None):
    req = urllib.request.Request(S + path, body and json.dumps(body).encode(),
                                 {"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.load(e)

def entries():
    with open(os.path.join(F, "ledger.jsonl")) as f:
        return [json.loads(line) for line in f]

def warns():
    return [e for e in entries() if e["type"] == "budget.warn"]

def verdict(folder):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = verify.main([folder])
    return code, out.getvalue().strip()

def say(tok, text):
    r = call("/say", tok, {"text": text})
    if r[0] != 200:
        check("say " + text[:30], False, r)

def spent():
    state = ledger.replay(entries())
    return sum(v for k, v in state.items() if k.startswith("job") and k.endswith(".spent_money"))

def newest():
    return list(call("/state", token("lena"))[1]["jobs"])[-1]

def prep():
    lena, ada, pete = token("lena"), token("ada"), token("pete")
    for i in call("/state", lena)[1]["open"]:
        call("/decide", lena, {"id": i, "decision": "deny"})
    s = spent()
    budget = (s + 2) / 0.8          # job one ends below 80 percent, job two ends on it (each costs 1)
    body = {"amount": budget, "desktop": "plant"}
    got = (call("/budget", lena, body)[0], call("/budget", pete, body)[0], call("/budget", ada, body)[0])
    check("budget: member 409, other desktop 403, admin 200", got == (409, 403, 200), got)
    before = len(warns())
    for text in (core.load_story()["request"], "approve the start", "approve the send"):
        say(lena, text)
    share = (s + 1) / budget
    check("job below 80 percent: no warning", len(warns()) == before and call("/state", lena)[1]["job"]["state"] == "done",
          "spent %g of %g = %.1f%%, warnings %d" % (s + 1, budget, 100 * share, len(warns()) - before))
    with open(NOTE, "w") as f:
        json.dump({"budget": budget, "spent": s + 1, "warns": len(warns()), "first": newest()}, f)

def job_two():
    lena = token("lena")
    say(lena, core.load_story()["request"])
    check("asked, not yet started: no new warning", len(warns()) == json.load(open(NOTE))["warns"])
    say(lena, "approve the start")
    say(lena, "approve the send")

def after():
    note, lena, ada, pete = json.load(open(NOTE)), token("lena"), token("ada"), token("pete")
    new, job = warns()[note["warns"]:], newest()
    check("exactly one new budget.warn in the Ledger", len(new) == 1 and job != note["first"],
          [(e["seq"], e["job"], e["data"]) for e in new])
    if new:
        e = new[0]
        check("it names job two, used 0.8, actor aurora, signed", (e["job"], round(e["data"]["used"], 6), e["actor"])
              == (job, 0.8, "aurora") and len(e["sig"]) == 128, "spent %g of %g" % (note["spent"] + 1, note["budget"]))
        start = [x["seq"] for x in entries() if x["type"] == "worker.started" and x["job"] == e["job"]]
        check("warned before the worker started", bool(start) and e["seq"] < start[0], (e["seq"], start))
        fed = [x for x in call("/state", lena)[1]["events"] if x["type"] == "budget.warn" and x["seq"] == e["seq"]]
        check("lena's interface feed carries the same entry", fed == [e], len(fed))
        theirs = [x for x in call("/state", pete)[1]["events"] if x["type"] == "budget.warn" and x["desktop"] == "plant"]
        other = call("/state?desktop=plant", pete)[0]
        check("finance sees no plant warning", not theirs and other == 403, (len(theirs), other))
    code, said = verdict(F)
    check("the signed chain verifies", code == 0, said)
    if new:
        copy = tempfile.mkdtemp()
        shutil.copytree(F, copy, dirs_exist_ok=True)
        path = os.path.join(copy, "ledger.jsonl")
        lines = open(path).read().splitlines(True)
        x = json.loads(lines[new[0]["seq"]])
        x["data"]["used"] = 0.5
        lines[new[0]["seq"]] = json.dumps(x, sort_keys=True) + "\n"
        open(path, "w").write("".join(lines))
        code, said = verdict(copy)
        check("a copy with the warning edited fails to verify", code == 1, said[:90])
        shutil.rmtree(copy)
    done = call("/state", lena)[1]["job"]["state"]
    check("job two still finishes", done == "done", done)
    check("admin lifts the budget again", call("/budget", ada, {"amount": 1000, "desktop": "plant"})[0] == 200)

mode = sys.argv[1] if len(sys.argv) > 1 else "all"
if mode in ("all", "prep"):
    prep()
if mode == "all":
    job_two()
if mode in ("all", "after"):
    after()
print("warn_check %s: %d of %d passed" % (mode, sum(results), len(results)))
sys.exit(0 if results and all(results) else 1)
