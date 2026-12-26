"""Manufacturing story for the ledger. python3 -m aurora_slice.story DIR [--mock-noca] [--baseline]

Real: the contracts, and unless --mock-noca the pinned NOCA agent (its CLI and SQLite store).
MOCK: the model (local stub), the mail server (a folder), Buzz (in memory), and with --mock-noca the
NOCA worker (replays tests/noca_recorded.json). No GPU, KVM, Incus, or real desktop is used."""
import importlib.util, json, os, shutil, subprocess, sys, tempfile, threading
from http.server import ThreadingHTTPServer
from aurora_contracts import ask, gate, job as jobs, permissions as perm, settings
from aurora_contracts.adapters.base import Adapter, Op
from aurora_contracts.adapters.buzz import Buzz
from aurora_contracts.adapters.noca import Noca, NocaBridge
from .ledger import WorkLedger

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class MockMail(Adapter):
    """MOCK mail server: a sent message is a file in the outbox."""
    component = "mockmail"
    ops = (Op("send", "send", "mock", "Send this", ("name", "text")),)
    def build(self, op, args):
        return args

def real_noca(tmp):
    spec = importlib.util.spec_from_file_location("noca_live", os.path.join(ROOT, "tools", "noca_live.py"))
    live = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, ["noca_live", ROOT]
    spec.loader.exec_module(live)
    sys.argv = argv
    srv = ThreadingHTTPServer(("127.0.0.1", 0), live.Model)      # MOCK model
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = "http://127.0.0.1:%d" % srv.server_port
    cfg = os.path.join(tmp, "agent.toml")
    with open(cfg, "w") as f:
        f.write('state_dir = "state"\n[models.default]\nmodel = "stub"\nbase_url = "%s/v1"\napi_key = "stub"\n'
                '[services]\ncomputer_use_url = "%s"\nbrowser_url = "%s"\nterminal_use_url = "%s"\nauth_token = "stub"\n' % (url, url, url, url))
    path = subprocess.check_output([sys.executable, "-B", os.path.join(ROOT, "tools", "nocapath.py")], text=True).strip()
    env = {k: v for k, v in os.environ.items() if not k.lower().endswith("_proxy")}
    env.update(PYTHONPATH=path, PYTHONDONTWRITEBYTECODE="1", NO_PROXY="127.0.0.1", no_proxy="127.0.0.1")
    def transport(req):
        r = subprocess.run([sys.executable, "-m", "noca_agent", "--config", cfg, *req["argv"][1:]], env=env,
                           cwd=tmp, capture_output=True, text=True, timeout=90)
        return json.loads(r.stdout.strip().splitlines()[-1])
    return transport

def mock_noca(decision, outdir):
    with open(os.path.join(ROOT, "tests", "noca_recorded.json")) as f:
        replies = json.load(f)[decision]
    def transport(req):
        op = req["argv"][1]
        i = next(i for i, c in enumerate(replies) if c["op"] == op)
        if op == "resume" and decision == "approve":
            with open(os.path.join(outdir, "report.txt"), "w") as f:
                f.write("APPROVED-EFFECT")
        return replies.pop(i)["out"]
    return transport

def reports():
    import glob
    return set(glob.glob("/tmp/noca-agent-%d/*/report.txt" % os.getuid()))

def run(folder, mock=False, baseline=False, check=None):
    """check(ledger, label) runs after every story step."""
    folder = os.path.abspath(folder)
    led = WorkLedger(folder, record=not baseline)
    step = (lambda label: check(led, label)) if check else (lambda label: None)
    outbox, work = os.path.join(folder, "outbox"), os.path.join(folder, "worker-files")
    os.makedirs(outbox), os.makedirs(work)
    led.watch_files("outbox", outbox), led.watch_files("workerfiles", work)
    olga = perm.Principal("olga", "Owner", clearance="restricted")
    viewer = perm.Principal("vi", "Viewer", desktops=frozenset({"plant"}))
    g = led.watch("gate", gate.Gate())

    for jid, decision in (("t1", "approve"), ("t2", "deny")):
        tmp = tempfile.mkdtemp(prefix="slice-noca-")
        transport = mock_noca(decision, work) if mock else real_noca(tmp)
        noca = led.watch("noca" + jid, Noca(transport, g, led))
        job = jobs.Job(jid, "olga", "plant", "line3", ("nora",), ("noca",), 1.0, 10, ledger=led)
        led.watch("job" + jid, job)
        step(jid + " created")
        bridge = led.watch("bridge" + jid, NocaBridge(noca, job, olga, "nora"))
        args = {"task_id": jid, "query": "Write the report file", "mode": "sequential"}
        before = reports()
        try:
            noca.call(olga, "run", "plant", args)
        except gate.Held as h:
            step(jid + " run held")
            token = g.approve(h.item["id"], olga)
            step(jid + " run approved")
            noca.call(olga, "run", "plant", args, approval=token)
        step(jid + " run")
        items = bridge.pull()
        step(jid + " held in Decide")
        try:
            bridge.decide(items[0]["id"], viewer, decision="approve")
            raise SystemExit("FAIL: a viewer decided")
        except perm.Refused:
            step(jid + " viewer refused")
        bridge.decide(items[0]["id"], olga, decision=decision)
        for f in reports() - before:                 # what the real worker wrote, moved under the ledger's eye
            shutil.move(f, os.path.join(work, "report.txt" if jid == "t1" else jid + "-report.txt"))
        led.commit("nora", jid + " files")
        step(jid + " decided " + decision)
        if decision == "approve":
            job.spend(0.1)
            step(jid + " spend")
            with open(os.path.join(work, "report.txt")) as f:
                ok = f.read() == "APPROVED-EFFECT"
            job.check("checker", ok, ["report.txt read back from disk"], verified_steps=[0])
            step(jid + " verified")

    mail = led.watch("mockmail", MockMail(lambda req: open(os.path.join(outbox, req["name"]), "w").write(req["text"]), g, led))
    for name, approve in (("sent.txt", True), ("never.txt", False)):
        try:
            mail.call(olga, "send", "plant", {"name": name, "text": "shift report"})
        except gate.Held as h:
            step(name + " send held")
            if approve:
                token = g.approve(h.item["id"], olga)
                step(name + " approved")
                mail.call(olga, "send", "plant", {"name": name, "text": "shift report"}, approval=token)
                led.commit("olga", "outbox")
                step(name + " sent")

    parts = {}
    st = led.watch("settings", settings.Settings(led, parts))
    a = led.watch("ask", ask.Ask(st))
    a.request("turn on quiet hours at 10 pm", olga)
    step("ask")
    a.undo(olga)
    step("ask undone")
    buzz = led.watch("buzz", Buzz(lambda event: {"ok": True}, g, led))       # MOCK Buzz
    buzz.call(olga, "create_group", "plant", {"name": "line3", "type": "stream", "channel": "c-1", "label": "internal"})
    step("group made")
    with open(os.path.join(folder, "state.json"), "w") as f:
        json.dump({"state": json.loads(json.dumps(led.snapshot())), "folders": {"outbox": outbox, "workerfiles": work}}, f)
    return led

if __name__ == "__main__":
    mock, baseline = "--mock-noca" in sys.argv, "--baseline" in sys.argv
    led = run(sys.argv[1], mock=mock, baseline=baseline)
    print("MOCKED: model, mail server, Buzz" + (", NOCA worker" if mock else "") + " | REAL: contracts" + ("" if mock else ", NOCA agent"))
    print("jobs:", {e["job"]: e["type"] for e in led.feed() if e["type"] in ("verify.pass", "job.failed")})
    print("outbox:", sorted(os.listdir(os.path.join(led.folder, "outbox"))), "| worker files:", sorted(os.listdir(os.path.join(led.folder, "worker-files"))))
    if baseline:
        print("BASELINE (events only): %d operations changed state and left no ledger entry: %s" % (len(led.silent), led.silent))
