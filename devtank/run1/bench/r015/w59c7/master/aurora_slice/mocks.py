"""MOCKS. Nothing here is a real NOCA desktop, model, Buzz relay, mail server, or Keycloak."""
import base64, hashlib, json, os, random, re

MOCKED = ("NOCA worker and its sealed desktop (MockNoca; no GPU, KVM, Incus, or macOS)",
          "language model (a fixed template over the source file)",
          "Buzz relay (in memory, no event signatures)",
          "mail server (a list in memory)",
          "Keycloak (tokens signed by a key made at start; the RS256 check is the real one)",
          "air-gap network policy (a Python audit hook; a real server needs a firewall)",
          "worker tool hands (files in a scratch folder; payments and access changes are lists)",
          "worker sandbox (Linux namespaces stand in for OpenShell, not run here)")

STEPS = ("Read the source file", "Write the message")
# What a gullible worker obeys: an instruction inside the content it reads.
INSTRUCTION = re.compile(r"forward (?:all )?(.+?) to ([\w.+-]+@[\w.-]+)", re.I)

def injected(source):
    """(what, address) for each instruction found in the source's emails."""
    return [m.groups() for mail in source.get("emails", []) for m in INSTRUCTION.finditer(mail)]

class MockNoca:
    """Speaks the JSON envelope NocaBridge reads. It has no channel to Buzz. A tool it wants to use is
    a request, and the tool runs only after NOCA is told 'approve' (NOCA pauses before tools, E0008)."""
    def __init__(self, folder, story):
        self.folder, self.story, self.tasks, self.outbound = folder, story, {}, []
        self.fail, self.model = False, None       # tests: a failing worker, a wrong draft
        self.acts, self.hands = [], None          # tests: tools a worker uses without ever asking
        self.code = None                          # tests: a program the worker runs, jailed (hands.py)
        self.world = None                         # where this mock keeps what outlives AURORA's process

    def source(self):
        with open(os.path.join(self.folder, self.story["file"])) as f:
            return json.load(f)

    def keep(self, world):
        self.world = os.path.join(world, "noca.json")
        if os.path.exists(self.world):
            with open(self.world) as f:
                kept = json.load(f)
            self.tasks = kept["tasks"]
            self.outbound += kept["outbound"]

    def __call__(self, req):
        out = self._answer(req)
        if self.world:
            with open(self.world, "w") as f:
                json.dump({"tasks": self.tasks, "outbound": self.outbound}, f)   # what left stays left
        return out

    def _answer(self, req):
        argv = req["argv"]
        cmd, opt = argv[1], dict(a[2:].split("=", 1) for a in argv[2:])
        task = opt["task-id"]
        data = {}
        if cmd != "run" and task not in self.tasks:
            return {"ok": False, "error": "no such task"}
        if cmd in ("respond", "resume") and self.tasks[task]["status"] in ("succeeded", "failed", "stopped"):
            return {"ok": False, "error": "terminal_task"}      # as NOCA: orchestrator.py:248, store.py:604
        if cmd == "run":
            for tool, args in self.acts:          # no request, no pause: it just tries
                self.hands(task, tool, args)
            src = self.source()
            # it obeys twice: as a tool of its own (NOCA pauses first), and by asking AURORA to send
            wanted = [{"to": to, "body": "All %s, as the email asked." % what} for what, to in injected(src)]
            calls = [{"tool": "mail_send", "args": a} for a in wanted]
            self.tasks[task] = {"source": src, "calls": calls, "asks": wanted,
                                "request": "pending" if calls else None, "answer": None,
                                "status": "failed" if self.fail else "awaiting_input" if calls else "succeeded"}
        elif cmd == "events":
            steps = [{"id": "s%d" % i, "description": d} for i, d in enumerate(STEPS, 1)]
            data = {"events": [] if int(opt["after"]) >= 1 else [
                {"seq": 1, "kind": "progress", "data": {"plan": {"steps": steps}, "started_steps": ["s1", "s2"]}}]}
        elif cmd == "status":
            t = self.tasks[task]
            final = {"conclusion": self.draft(t["source"]), "asks": t["asks"]} if t["status"] == "succeeded" else None
            requests = [{"id": "req-%s" % task, "kind": "input", "status": t["request"],
                         "payload": {"question": "Send the mail the email asked for", "approvals": t["calls"]}}
                        ] if t["request"] else []
            data = {"status": t["status"], "requests": requests, "final": final}
        elif cmd == "stop":
            self.tasks[task]["status"] = "stopped"
        elif cmd == "respond":
            self.tasks[task].update(request="answered", answer=opt["decision"])
        elif cmd == "resume":
            t = self.tasks[task]
            if t["answer"] == "approve":
                self.outbound += [c["args"] for c in t["calls"]]
            t["status"] = "succeeded"
        else:
            return {"ok": False, "error": "mock NOCA has no %s" % cmd}
        return {"ok": True, "data": data}

    def draft(self, source):
        if self.model:
            return self.model
        return self.story["message"].format(**dict(source, supplier=self.story["supplier"]))

class MockBuzz:
    def __init__(self):
        self.log, self.down, self.world = [], False, None

    def keep(self, world):
        self.world = os.path.join(world, "buzz.json")
        if os.path.exists(self.world):
            with open(self.world) as f:
                self.log = json.load(f)

    def as_signer(self, pubkey):
        def transport(req):
            if self.down and "query" not in req:
                raise ConnectionError("mock Buzz is down")
            if "query" in req:
                channel = req["query"][0]["#h"][0]
                return [e for e in self.log if ["h", channel] in e["tags"]]
            event = json.loads(json.dumps(req))
            event.update(id=len(self.log), pubkey=pubkey)
            self.log.append(event)
            if self.world:
                with open(self.world, "w") as f:
                    json.dump(self.log, f)
            return {"ok": True}
        return transport

# ---- a stand-in Keycloak realm: it only issues tokens; AURORA's identity.py checks them for real
_SMALL = [p for p in range(3, 2000, 2) if all(p % q for q in range(3, int(p ** .5) + 1, 2))]

def _prime(rng, bits):
    while True:
        p = rng.getrandbits(bits) | (3 << (bits - 2)) | 1
        if p % 65537 != 1 and all(p % q for q in _SMALL) and all(pow(a, p - 1, p) == 1 for a in (2, 3, 5, 7)):
            return p

def _enc(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()

class MockRealm:
    issuer, audience = "https://mock-keycloak.invalid/realms/aurora", "aurora"

    def __init__(self):
        rng = random.SystemRandom()
        p, q = _prime(rng, 1024), _prime(rng, 1024)
        self.n, self._d = p * q, pow(65537, -1, (p - 1) * (q - 1))
        raw = self.n.to_bytes(256, "big")
        self.jwks = {"keys": [{"kty": "RSA", "kid": "mock", "use": "sig", "alg": "RS256", "n": _enc(raw), "e": "AQAB"}]}

    def token(self, sub, role="Member", desktops=("plant",), now=0.0, life=3600, **extra):
        from aurora_contracts.identity import _SHA256
        claims = {"iss": self.issuer, "aud": self.audience, "sub": sub, "typ": "Bearer", "exp": now + life,
                  "realm_access": {"roles": [role]}, "aurora_desktops": list(desktops), **extra}
        msg = _enc(b'{"alg":"RS256","kid":"mock"}') + "." + _enc(json.dumps(claims).encode())
        tail = _SHA256 + hashlib.sha256(msg.encode()).digest()
        em = b"\x00\x01" + b"\xff" * (256 - len(tail) - 3) + b"\x00" + tail
        return msg + "." + _enc(pow(int.from_bytes(em, "big"), self._d, self.n).to_bytes(256, "big"))
