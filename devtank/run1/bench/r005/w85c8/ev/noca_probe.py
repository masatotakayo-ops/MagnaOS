"""Drive the real NOCA agent CLI from outside: does it hold before an effect, survive
process exit, and resume on approve or deny? Model and target desktop are local mocks.
Usage: <venv python> noca_probe.py > ev/noca_probe.out.json   (NOCA_REPO overrides the clone path; about 70 s;
venv: python 3.13 with pydantic-ai-slim[openai,mcp]==2.54.0, httpx2, Pillow 13, PyYAML, cryptography, jsonschema)"""
import json, os, re, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

REPO = os.environ.get("NOCA_REPO", "/tmp/claude-0/s/810509977660/bench/NOCA")
CALLS = []          # every request that reached the target-desktop mock
COMMAND = {"v": ""} # the shell command the mock model will try to run

def walk_ids(messages):
    return re.findall(r'observation_id\\?"\s*:\s*\\?"([^"\\]+)', json.dumps([m for m in messages if m.get("role") == "tool"]))

def model_reply(body):
    tools = {t["function"]["name"] for t in body.get("tools", [])}
    msgs = body["messages"]
    if "propose_plan" in tools:
        return "propose_plan", {"steps": [{"id": "a", "description": "Run the command", "profile": "terminal_use"}],
                                "requirements": ["The command ran"]}
    if "assess" in tools:
        user = next(m["content"] for m in msgs if m["role"] == "user")
        data = json.loads(user if isinstance(user, str) else user[0]["text"])["context"]
        res = next(r for r in reversed(data["results"]) if r.get("output") and r["output"].get("evidence"))
        return "assess", {"conclusion": "done", "requirements": [
            {"requirement_id": q["requirement_id"], "status": "satisfied", "reason": "observed",
             "evidence": [{"step_id": res["step_id"], "observation_id": res["output"]["evidence"][0]}]}
            for q in data["requirements"]]}
    ids = walk_ids(msgs)
    denied = any(m.get("role") == "tool" and "denied" in json.dumps(m).lower() for m in msgs)
    if ids or denied:
        return "terminate", {"status": "completed" if ids else "failed", "conclusion": "checked", "evidence": ids[:1]}
    return "terminal", {"command": "run", "shell_command": COMMAND["v"]}

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, obj):
        b = json.dumps(obj).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        CALLS.append(["GET", self.path, ""]); self._send({"success": True, "return_code": 0, "output": "ok", "working_directory": "/tmp"})
    def do_DELETE(self): self.do_GET()
    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode()
        if self.path.endswith("/chat/completions"):
            name, args = model_reply(json.loads(raw))
            return self._send({"id": "x", "object": "chat.completion", "created": 0, "model": "test-model",
                "choices": [{"index": 0, "finish_reason": "tool_calls", "message": {"role": "assistant", "content": None,
                    "tool_calls": [{"id": "call-" + name, "type": "function",
                                    "function": {"name": name, "arguments": json.dumps(args)}}]}}],
                "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}})
        CALLS.append(["POST", self.path, raw])
        self._send({"success": True, "return_code": 0, "output": "ok", "working_directory": "/tmp"})

def main():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = "http://127.0.0.1:%d" % srv.server_port
    root = tempfile.mkdtemp(prefix="noca-probe-")
    cfg = os.path.join(root, "config.toml")
    open(cfg, "w").write(f'''state_dir = "state"
[models.default]
model = "test-model"
base_url = "{url}/v1"
api_key = "mock-key"
[services]
computer_use_url = "{url}"
browser_url = "{url}"
terminal_use_url = "{url}"
auth_token = "mock-token"
''')
    env = {k: v for k, v in os.environ.items() if not k.lower().endswith("_proxy") and not k.startswith("NOCA_")}
    env.update(PYTHONPATH=os.path.join(REPO, "agent", "src"), PYTHONDONTWRITEBYTECODE="1")

    def cli(*args):
        p = subprocess.run([sys.executable, "-m", "noca_agent", "--config", cfg, "--state-dir", os.path.join(root, "state"), *args],
                           capture_output=True, text=True, env=env, timeout=90)
        try: return json.loads(p.stdout.strip().splitlines()[-1])
        except Exception: return {"ok": False, "raw": p.stdout[-800:], "stderr": p.stderr[-1500:]}

    def effects():  # calls that actually executed a command on the target
        return [c for c in CALLS if c[0] == "POST" and "/command/" in c[1]]

    def scenario(task, command, decision, approve_all=False):
        CALLS.clear(); COMMAND["v"] = command
        first = cli("run", "--task-id", task, "--query", "do it", "--mode", "sequential",
                    *(["--approve-tools"] if approve_all else []))
        data = first.get("data") or {}
        out = {"task": task, "command": command, "approve_tools": approve_all,
               "after_run": {"status": data.get("status"), "error": first.get("error") or first.get("stderr"),
                             "effects": len(effects())}}
        if decision:
            st = cli("status", "--task-id", task).get("data") or {}
            pend = [r for r in st.get("requests", []) if r.get("status") == "pending"]
            if not pend:
                out["no_pending_request"] = st; return out
            out["pending_payload"] = pend[0]["payload"]
            r = cli("respond", "--task-id", task, "--request-id", pend[0]["id"], "--decision", decision)
            out["after_respond"] = {"ok": r.get("ok"), "effects": len(effects())}
            res = cli("resume", "--task-id", task)
            out["after_resume"] = {"status": (res.get("data") or {}).get("status"), "error": res.get("error"),
                                   "effects": len(effects()), "bodies": [c[2][:200] for c in effects()]}
        ev = cli("events", "--task-id", task, "--limit", "1000").get("data") or {}
        out["event_types"] = [e.get("type") or e.get("kind") for e in ev.get("events", [])]
        return out

    results = [scenario("t-approve", "rm -rf /data/invoices", "approve"),
               scenario("t-deny", "rm -rf /data/invoices", "deny"),
               scenario("t-harmless", "ls /tmp", "approve"),
               scenario("t-approveall", "rm -rf /data/invoices", None, approve_all=True)]
    sys.path.insert(0, os.path.join(REPO, "agent", "src")); sys.dont_write_bytecode = True
    from noca_agent.executor import needs_approval
    table = [("computer", {}), ("computer_action", {"actions": [{"action": "move_pointer"}]}), ("accessibility", {}),
             ("terminal", {"command": "run", "shell_command": "ls"}), ("terminal", {"command": "read_file"}),
             ("local_file", {"command": "write"}), ("browser", {"command": "content"})]
    print(json.dumps({"scenarios": results, "needs_approval": [[t, a, needs_approval(t, a)] for t, a in table]}, indent=1))

main()
