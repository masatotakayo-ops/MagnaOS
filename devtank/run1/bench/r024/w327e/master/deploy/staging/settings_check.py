"""Run inside the slice service (deploy/settings_live.sh does it): the Settings door on the running stack.
  change          200, 200 with no change, 200, through the API
  door            expected codes for who and what, before any change
  count AIR MODEL per desktop: what is in force; per chain: how often each change is recorded
  send            what an approved send does while air-gapped is on
  outage          run while the model service is stopped"""
import glob, json, sys, urllib.error, urllib.request
sys.path[:0] = ["/app", "/app/deploy/staging"]
from live_check import S, call, check, need, say, state, story

WHO = (("lena", "plant"), ("pete", "finance"), ("lena", "personal"), ("ada", "personal"))
M = "aur.answer_model"

def recorded(path):
    out = {}
    for line in open(path):
        e = json.loads(line)
        if e["type"] == "setting.changed":
            out[e["data"]["key"]] = out.get(e["data"]["key"], 0) + 1
    return out

def post(user, key, value):
    return call("/settings", user, {"key": key, "value": value})

def values(user="ada"):
    code, out = call("/settings", user)
    need(code == 200, (code, out))
    return {r["key"]: r for r in out["settings"]}

def door():
    try:
        urllib.request.urlopen(S + "/settings", timeout=20)
        raise AssertionError("unsigned was answered")
    except urllib.error.HTTPError as e:
        need(e.code == 401, ("unsigned", e.code))
    before = recorded("/data/_workspace/ledger.jsonl") if glob.glob("/data/_workspace/ledger.jsonl") else {}
    got = [post("lena", "sys.airgap", True)[0], post("vic", "sys.airgap", True)[0], post("ada", "sys.airgap", "yes")[0],
           post("ada", "aur.gate", False)[0], post("ada", M, "no-such-model")[0]]
    need(got == [409] * 5, got)
    need(recorded("/data/_workspace/ledger.jsonl") == before, "a refused change was recorded")
    need(not values("lena")["sys.airgap"]["can_change"] and values("ada")["sys.airgap"]["can_change"], "can_change")
    return "unsigned 401; member, viewer, wrong type, gate off, unknown model 409; nothing recorded"

def count(air, model):
    air = air == "on"
    want = "STAND-IN: no model ran." + ("" if model == "stand-in" else " Asked for %s." % model)
    rows = []
    for user, d in WHO:
        code, out = say(d, "status", user)
        need(code == 200, (user, d, code, out))
        code2, got = call("/model/ask", user, {"desktop": d, "text": "one line"})
        need(code2 == 200, (user, d, code2, got))
        rows.append((user + ":" + d, out["said"].endswith("air-gapped"), got["said"]))
    for r in rows:
        print("  desktop %-14s air-gapped=%s model said %r" % r)
    wide = call("/workspace", "ada")[1]["desktops"]
    chains = {p.split("/")[2]: recorded(p) for p in sorted(glob.glob("/data/*/ledger.jsonl"))}
    for d, c in chains.items():
        print("  chain %-28s setting.changed %s" % (d, c or "none"))
    bad = [r for r in rows if r[1] != air or r[2] != want]
    need(not bad, ("desktops not in force", bad))
    need({v["airgapped"] for v in wide.values()} == {air}, ("workspace view", wide))
    top = chains.pop("_workspace", {})
    once = {"sys.airgap": 1, M: 1} if air else {}
    need(top == once, ("workspace chain", top, "want", once))
    need(not any(chains.values()), ("recorded on a desktop too", chains))
    v = values()
    need((v["sys.airgap"]["value"], v[M]["value"]) == (air, model), v["sys.airgap"])
    return "%d of %d desktops air-gapped=%s on model %s; recorded once in the workspace chain, 0 in %d desktop chains" % (
        len(rows), len(rows), air, model, len(chains))

def change():
    got = [post("ada", "sys.airgap", True), post("ada", "sys.airgap", True), post("ada", M, "stand-in-b")]
    need([(c, o.get("changed")) for c, o in got] == [(200, True), (200, False), (200, True)], got)
    return "200 changed, 200 same value again no change, 200 changed"

def send():
    code, out = say("plant", story["plant"]["request"], "lena")
    need(code == 200, (code, out))
    seen = ["ask %d" % code]
    for _ in range(3):
        st = state("plant", "lena")
        if not st["open"]:
            break
        i = st["open"][0]
        code, out = call("/decide", "ada", {"id": i, "decision": "approve", "desktop": "plant"})
        seen.append("approve %s %d %s" % (i, code, json.dumps(out)[:200]))
        if code != 200:
            break
    st = state("plant", "lena")
    seen.append("jobs %s, group messages %s, open %s" % (st["jobs"], st["sent"], st["open"]))
    return " | ".join(seen)

def outage():
    before = recorded("/data/_workspace/ledger.jsonl")
    code, out = post("ada", M, "stand-in")
    need(code == 503, (code, out))
    need(values()[M]["options"] is None and values()[M]["value"] == "stand-in-b", values()[M])
    need(recorded("/data/_workspace/ledger.jsonl") == before, "recorded during the outage")
    return "model change 503, screen still reads 200, nothing recorded"

if __name__ == "__main__":
    what = sys.argv[1]
    fn = {"door": door, "count": lambda: count(*sys.argv[2:4]), "send": send, "change": change, "outage": outage}[what]
    check(" ".join(sys.argv[1:]), fn)
    print("PROBE-END")
