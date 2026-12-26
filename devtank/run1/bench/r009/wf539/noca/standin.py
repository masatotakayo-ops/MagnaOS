"""A stand-in NOCA worker: the REAL noca-agent CLI, orchestrator, and SQLite store, each command in a
fresh process. Only the model and the three desktop services are stand-ins (one local HTTP server).
Needs NOCA_SRC (NOCA/agent/src) and a Python that already has NOCA's requirements (NOCA_PY)."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json, os, re, subprocess, tempfile
from pathlib import Path
from threading import Thread

class Worker:
    def __init__(self, steps=("verify",), ask=False):
        self.steps, self.ask, self.calls, self.argvs = steps, ask, [], []
        outer = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_POST(self):
                raw = self.rfile.read(int(self.headers.get("Content-Length", "0")))
                data = json.loads(raw) if raw else {}
                body = outer.reply(self.path, data)
                out = json.dumps(body).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(out)))
                self.end_headers()
                self.wfile.write(out)

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), H)
        Thread(target=self.server.serve_forever, daemon=True).start()
        self.dir = tempfile.TemporaryDirectory()
        root = Path(self.dir.name)
        url = "http://127.0.0.1:%d" % self.server.server_port
        self.config = root / "config.toml"
        self.config.write_text('state_dir = %s\n[models.default]\nmodel = "test"\nbase_url = "%s/v1"\n'
                               '[services]\ncomputer_use_url = "%s"\nbrowser_url = "%s"\nterminal_use_url = "%s"\n'
                               '[limits]\nmax_model_requests = 40\nrequest_timeout_seconds = 5\n'
                               % (json.dumps(str(root / "state")), url, url, url, url))

    def close(self):
        self.server.shutdown(); self.server.server_close(); self.dir.cleanup()

    def reply(self, path, data):
        if path != "/v1/chat/completions":
            self.calls.append(data.get("shell_command") or path)
            return {"success": True, "return_code": 0, "output": "check", "working_directory": "/tmp"}
        tools = {t["function"]["name"] for t in data["tools"]}
        if "propose_plan" in tools:
            tool, args = "propose_plan", {"steps": [{"id": s, "description": "Run echo %s and verify output" % s,
                                                     "profile": "terminal_use", "dependencies": []} for s in self.steps]}
        elif "assess" in tools:
            context = json.loads(data["messages"][-1]["content"])["context"]
            seen = next(r for r in context["results"] if r["output"] and r["output"]["evidence"])
            tool, args = "assess", {"conclusion": "Output verified", "requirements": [
                {"requirement_id": r["requirement_id"], "status": "satisfied", "reason": "Observed command output",
                 "evidence": [{"step_id": seen["step_id"], "observation_id": seen["output"]["evidence"][0]}]}
                for r in context["requirements"]]}
        else:
            text = " ".join(m["content"] for m in data["messages"] if m["role"] == "user" and isinstance(m["content"], str))
            step = re.search(r"Step ([^:]+):", text).group(1)
            done = [m for m in data["messages"] if m["role"] == "tool"]
            if done:
                try:
                    obs = [json.loads(done[-1]["content"])["observation_id"]]
                    tool, args = "terminate", {"status": "completed", "conclusion": "check verified", "evidence": obs}
                except (ValueError, KeyError, TypeError):    # a denied call, or an answer: end the step, not done
                    tool, args = "terminate", {"status": "failed", "conclusion": "not run", "evidence": []}
            elif self.ask:
                tool, args = "ask_user", {"question": "Which release?"}
            else:
                tool, args = "terminal", {"command": "run", "shell_command": "echo " + step}
        return {"id": "r", "object": "chat.completion", "created": 1, "model": "test",
                "choices": [{"index": 0, "finish_reason": "tool_calls", "message": {
                    "role": "assistant", "content": None, "tool_calls": [{"id": "call-%s-%d" % (tool, len(data["messages"])),
                        "type": "function", "function": {"name": tool, "arguments": json.dumps(args)}}]}}],
                "usage": {"prompt_tokens": 10, "completion_tokens": 10, "total_tokens": 20}}

    def __call__(self, req):
        """The adapter's transport: run the argv the adapter built, return what the CLI printed."""
        argv = req["argv"]
        assert argv[0] == "noca-agent"
        self.argvs.append(argv[1:])
        env = {k: v for k, v in os.environ.items() if not k.startswith("NOCA_AGENT_")}
        env["PYTHONPATH"] = os.environ["NOCA_SRC"]
        r = subprocess.run([os.environ["NOCA_PY"], "-B", "-m", "noca_agent", "--config", str(self.config), *argv[1:]],
                           capture_output=True, text=True, env=env, cwd=self.dir.name, timeout=60)
        return r.stdout
