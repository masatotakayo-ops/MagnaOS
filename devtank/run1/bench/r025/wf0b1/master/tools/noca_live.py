"""LIVE: real NOCA 0807956 agent (CLI subprocesses, its SQLite store) + NocaBridge. Only the
model is a local stub HTTP server speaking the OpenAI chat format. Usage: noca_live.py MASTER [--record]"""
import glob, json, os, re, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(sys.argv[1]))
sys.dont_write_bytecode = True
from aurora_contracts import events, gate, job as jobs, permissions as perm
from aurora_contracts.adapters.noca import Noca, NocaBridge

TOOL_CALLS = {"n": 0}
class Model(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):          # the target services NOCA asks about its desktop
        self.reply({"success": True, "return_code": 0, "output": "ok", "working_directory": "/tmp", "ok": True, "data": {}})

    def reply(self, obj):
        body = json.dumps(obj).encode()
        self.send_response(200); self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(body))); self.end_headers(); self.wfile.write(body)

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("content-length") or 0))
        if not self.path.endswith("/chat/completions"):
            return self.do_GET()
        req = json.loads(raw)
        names = [t["function"]["name"] for t in req.get("tools", [])]
        msgs = req["messages"]
        text = json.dumps(msgs)
        TOOL_CALLS["n"] += 1
        def say(name, args):
            return name, args, "c%d" % TOOL_CALLS["n"]
        if "propose_plan" in names:
            call = say("propose_plan", {"steps": [{"id": "a", "description": "Write the report file",
                   "profile": "terminal_use", "dependencies": [], "reuse": False}]})
        elif "assess" in names:
            ctx = next(json.loads(m["content"]) for m in msgs if m["role"] == "user" and isinstance(m["content"], str))["context"]
            r = next(r for r in reversed(ctx["results"]) if r["output"] and r["output"]["evidence"])
            call = say("assess", {"conclusion": "Report written", "requirements": [
                {"requirement_id": q["requirement_id"], "status": "satisfied", "reason": "Observed",
                 "evidence": [{"step_id": r["step_id"], "observation_id": r["output"]["evidence"][0]}]}
                for q in ctx["requirements"]]})
        else:
            returns = [m for m in msgs if m["role"] == "tool"]
            if not returns:
                call = say("local_file", {"command": "write", "path": "report.txt", "content": "APPROVED-EFFECT"})
            elif "observation_id" in str(returns[-1]["content"]):
                ids = re.findall(r'observation_id\\?"\s*:\s*\\?"([^"\\]+)', json.dumps(returns))
                call = say("terminate", {"status": "completed", "conclusion": "checked", "evidence": ids[-1:]})
            else:      # the call was denied
                call = say("terminate", {"status": "failed", "conclusion": "denied by a person", "evidence": []})
        name, args, cid = call
        self.reply({"id": "x", "object": "chat.completion", "created": 1, "model": "stub",
            "choices": [{"index": 0, "finish_reason": "tool_calls", "message": {"role": "assistant", "content": None,
                "tool_calls": [{"id": cid, "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}]}}],
            "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}})

def main(decision):
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Model)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    tmp = tempfile.mkdtemp(prefix="noca-live-")
    cfg = os.path.join(tmp, "agent.toml")
    url = "http://127.0.0.1:%d" % srv.server_port
    open(cfg, "w").write('state_dir = "state"\n[models.default]\nmodel = "stub"\nbase_url = "%s/v1"\napi_key = "stub-model-key"\n'
        '[services]\ncomputer_use_url = "%s"\nbrowser_url = "%s"\nterminal_use_url = "%s"\nauth_token = "stub-service-token"\n' % (url, url, url, url))
    path = subprocess.check_output([sys.executable, "-B", os.path.join(HERE, "nocapath.py")], text=True).strip()
    env = dict(os.environ, PYTHONPATH=path, PYTHONDONTWRITEBYTECODE="1", NO_PROXY="127.0.0.1", no_proxy="127.0.0.1")
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        env.pop(k, None)       # the stub model is on loopback only
    log, record = [], []
    def transport(req):
        argv = req["argv"][1:]
        r = subprocess.run([sys.executable, "-m", "noca_agent", "--config", cfg, *argv], env=env, cwd=tmp,
                           capture_output=True, text=True, timeout=90)
        try:
            out = json.loads(r.stdout.strip().splitlines()[-1])
        except (IndexError, ValueError):
            raise SystemExit("no JSON from %s: %s" % (argv, r.stderr[-2000:]))
        log.append("%s -> ok=%s %s" % (argv[0], out["ok"], (out.get("data") or {}).get("status", out.get("error", ""))))
        record.append({"op": argv[0], "out": out})
        return out
    ledger = events.Ledger(*events.hmac_keys())
    g = gate.Gate()
    owner = perm.Principal("olga", "Owner", clearance="restricted")
    ad = Noca(transport, g, ledger)
    job = jobs.Job("t1", "olga", "plant", "p", ("nora",), ("noca",), 1.0, 10, ledger=ledger)
    bridge = NocaBridge(ad, job, owner, "nora")
    def reports():          # NOCA keeps task files under /tmp/noca-agent-<uid>/<hash of the task folder>/
        return set(glob.glob("/tmp/noca-agent-*/*/report.txt"))
    before = reports()
    args = {"task_id": "t1", "query": "Write the report file", "mode": "sequential"}
    try:
        ad.call(owner, "run", "plant", args)
    except gate.Held as h:
        ad.call(owner, "run", "plant", args, approval=g.approve(h.item["id"], owner))
    items = bridge.pull()
    print("after pull: job=%s items=%d files_written=%s" % (job.state, len(items), len(reports() - before)))
    for it in items:
        print("  item %s: %s | %s" % (it["id"], it["title"][:60], it["body"][:120]))
    viewer = perm.Principal("vi", "Viewer", desktops=frozenset({"plant"}))
    for bad in (viewer, perm.Principal("bot", "Member", kind="agent", owner="olga", desktops=frozenset({"plant"}))):
        try:
            bridge.decide(items[0]["id"], bad, decision="approve"); print("BAD: %s decided" % bad.id)
        except perm.Refused as e:
            print("refused %s: %s" % (bad.id, e))
    bridge.decide(items[0]["id"], owner, decision=decision)
    print("after %s: job=%s result=%r files_written=%s" % (decision, job.state, job.result, len(reports() - before)))
    print("ledger:", [e["type"] for e in ledger.events if e["type"] != "admin.action"])
    print("chain ok:", ledger.check(), "| pending gate items:", len(g.pending))
    print("cli:", *log, sep="\n  ")
    want = ("verifying", 1) if decision == "approve" else ("failed", 0)
    if (job.state, len(reports() - before)) != want or not ledger.check() or g.pending:
        raise SystemExit("FAIL: %s gave %s" % (decision, (job.state, len(reports() - before))))
    for f in reports() - before:
        print("written by the approved call:", f, repr(open(f).read()))
        os.remove(f)
    srv.shutdown()
    return record

if __name__ == "__main__":
    rec = {}
    for d in ("approve", "deny"):
        print("==== LIVE", d)
        rec[d] = main(d)
    if "--record" in sys.argv:
        with open(os.path.join(sys.argv[1], "tests", "noca_recorded.json"), "w") as f:
            # keep only what the bridge reads: progress events without the checkpoint
            for calls in rec.values():
                for c in calls:
                    d = c["out"].get("data") or {}
                    if "events" in d:
                        d["events"] = [{"seq": e["seq"], "kind": e["kind"], "data": {k: v for k, v in e["data"].items()
                                        if k in ("status", "plan", "started_steps", "request_id", "kind")}}
                                       for e in d["events"] if e["kind"] in ("progress", "request_queued", "response_recorded")]
                    elif "requests" in d:
                        c["out"]["data"] = {k: d[k] for k in ("status", "requests", "final")}
            json.dump(rec, f, indent=1)
