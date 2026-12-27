"""Run inside the slice service (deploy/workspace_check.sh does it). One workspace, one holder for
workspace settings, one history that shows a desktop put back older or deleted. PASS or FAIL per line;
the last line is PROBE-END."""
import os, shutil, subprocess, sys, time
sys.path[:0] = ["/app", "/app/deploy/staging"]
from live_check import call, check, core, need, say, state, story

AIR, WIDE = "turn %s air-gapped mode", "worker requests %s"

def aired(user, d):
    code, out = say(d, "status", user)
    need(code == 200, (d, code, out))
    return out["said"].endswith("air-gapped")

def view(user):
    code, out = call("/workspace", user)
    need(code == 200, (user, code, out))
    return out

def health():
    r = subprocess.run([sys.executable, "deploy/staging/slice_service.py", "health"],
                       capture_output=True, text=True, timeout=120)
    return r.returncode, "; ".join(l for l in r.stdout.splitlines() if "FAILED" in l)

def one_holder():
    for u, d in (("lena", "plant"), ("pete", "finance")):
        need(not aired(u, d), (d, "air-gapped before the test"))
    try:
        need(say("plant", AIR % "on", "ada")[0] == 200, "an admin could not turn it on")
        seen = {d: aired(u, d) for u, d in (("lena", "plant"), ("pete", "finance"), ("lena", "personal"))}
        need(all(seen.values()), ("set on plant, in force", seen))
    finally:
        say("plant", AIR % "off", "ada")
    need(not aired("pete", "finance"), "finance stayed air-gapped")
    return "set once on plant, in force on plant, finance, and a personal desktop, then off"

def who_may():
    for u, d in (("lena", "plant"), ("pete", "finance"), ("vic", "plant")):
        code, out = say(d, AIR % "on", u)
        need(code in (403, 409), (u, code, out))
    need(not aired("pete", "finance") and not aired("lena", "plant"), "a refused change took hold")
    return "a member and a viewer are refused and nothing moved"

def across():
    """One query over the desktops, and each person sees only their own."""
    seen = {u: set(view(u)["desktops"]) for u in ("lena", "pete", "ada")}
    mine = {u: {d for d in v if d.startswith("p_")} for u, v in seen.items()}
    need("plant" in seen["lena"] and "finance" not in seen["lena"], seen)
    need("finance" in seen["pete"] and "plant" not in seen["pete"], seen)
    need(not (mine["lena"] & mine["pete"]) and not (mine["ada"] & (mine["lena"] | mine["pete"])), ("personal", mine))
    code, out = call("/say", "ada", {"text": "show every desktop", "desktop": "plant"})
    need(code == 200 and {"plant", "finance"} <= set(out["desktops"]), (code, out))
    return "lena %d, pete %d, ada %d desktops; no personal desktop shown to another; Ask gives the same" % tuple(
        len(seen[u]) for u in ("lena", "pete", "ada"))

def anchored():
    """What the query quotes is what the workspace chain holds, and both chains verify."""
    from aurora_slice import verify, workspace
    from aurora_slice.ledger import check_folder, replay
    got = view("ada")
    bad, top = check_folder("/data/_workspace")
    need(not bad, bad)
    at = workspace.anchors_of(replay(top))
    for d, v in got["desktops"].items():
        need(at.get(d) == [v["entries"], v["head"]], (d, "quoted", v["entries"], "anchored", at.get(d, [None])[0]))
    need(workspace.problems("/data") == [], workspace.problems("/data"))
    text = open("/data/_workspace/ledger.jsonl").read()
    need(story["plant"]["request"] not in text and story["finance"]["request"] not in text, "desktop text on top")
    return "%d desktops match their anchor; top chain %d entries, no request text" % (len(got["desktops"]), len(top))

def move(user, d):
    """One job asked and denied: the desktop's chain grows."""
    code, out = say(d, story[d]["request"], user)
    need(code == 200, (d, code, out))
    for i in state(d, user)["open"]:
        if state(d, user)["decide"][i]["job"]:
            need(call("/decide", user, {"id": i, "decision": "deny", "desktop": d})[0] == 200, (d, "deny"))

def prepare():
    move("pete", "finance")
    need(say("plant", WIDE % "refuse only", "ada")[0] == 200, "admin could not set it")
    shutil.rmtree("/data/_old", ignore_errors=True)
    shutil.copytree("/data/finance", "/data/_old")
    before = state("finance")["entries"]
    move("pete", "finance")
    return "kept a finance copy of %d entries; finance then grew to %d" % (before, state("finance")["entries"])

def setting_survives():
    if os.path.exists("/data/_workspace/ledger.jsonl"):
        got = view("ada")["desktops"]
        need({v["worker_answer"] for v in got.values()} == {"refuse-only"}, got)
        return "after a restart every desktop reads refuse-only"
    raise AssertionError("no workspace ledger")

def refused_to_serve(why):
    def run():
        rc, said = health()
        need(rc != 0 and why in said, ("health", rc, said))
        code, out = call("/state?desktop=finance", "pete")
        need(code == 503, ("finance is served", code, out.get("entries")))
        need(state("plant")["chain_ok"], "plant is not served")
        return "health says %r; finance 503, plant served" % said[:110]
    return run

def whole_again():
    rc, said = health()
    need(rc == 0, (rc, said))
    need(state("finance")["chain_ok"], "finance not served")
    say("plant", WIDE % "in scope", "ada")
    return "the right copy is back: health passes and finance is served"

PHASES = {
    "holder": [("one holder for a workspace setting", one_holder), ("only who may change it", who_may),
               ("cross-desktop query keeps desktops apart", across), ("one history anchors each desktop", anchored)],
    "prepare": [("a setting and a desktop move before the fault", prepare)],
    "rolled": [("the setting survives the restart", setting_survives),
               ("an older copy of finance is refused", refused_to_serve("finance has"))],
    "gone": [("a deleted finance ledger is refused", refused_to_serve("finance has 0"))],
    "whole": [("repair", whole_again)],
}
for name, fn in PHASES[sys.argv[1]]:
    check(name, fn)
print("PROBE-END")
