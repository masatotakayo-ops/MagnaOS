"""Every slice endpoint refuses no token, a bad token, and the wrong desktop; the signed-in story completes."""
import http.client, json, os, threading, time

from aurora_slice.mockrealm import keypair, token, verify
from aurora_slice.server import ROUTES, make

OLGA = token("lena", "Member")
ASK = {"text": "Chase the delayed solder paste shipment"}
BODIES = {"/ask": ASK, "/decide": {"id": "D2", "decision": "approve"}, "/state": None, "/": None}
BAD = {   # why -> (Authorization header, expected status)
    "no token": (None, 401),
    "empty bearer": ("Bearer ", 401),
    "junk": ("Bearer abc", 401),
    "other key": ("Bearer " + token("olga", "Owner", key=keypair("forger")), 401),
    "expired": ("Bearer " + token("olga", "Owner", ttl=-1), 401),
    "other audience": ("Bearer " + token("olga", "Owner", aud="other"), 401),
    "not Bearer": ("Basic " + OLGA, 401),
    "member of another desktop": ("Bearer " + token("fin", "Member", ["finance"]), 403),
    "admin of another desktop": ("Bearer " + token("ada", "Admin", ["finance"], aurora_admin_of=["finance"]), 403),
    "agent on this desktop": ("Bearer " + token("bot", "Member", aurora_kind="agent", aurora_owner="lena"), 403),
    "cleared only for open": ("Bearer " + token("oli", "Member", aurora_clearance="open"), 403),
    "guest": ("Bearer " + token("gus", "Guest", aurora_guest_until=time.time() + 60), 403),
}


def serve(**kw):
    s = make(0, mockup=os.path.join(os.path.dirname(os.path.abspath(__file__)), "mockup.html"), **kw)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


def call(s, method, path, auth, body=None):
    c = http.client.HTTPConnection("127.0.0.1", s.server_port, timeout=10)
    h = {"Content-Type": "application/json"}
    if auth is not None:
        h["Authorization"] = auth
    c.request(method, path, None if body is None else json.dumps(body), h)
    r = c.getresponse()
    out = r.status, r.read()
    c.close()
    return out


def snapshot(app):
    return (len(app.ledger.events), app.n, app.text, app.worker and (len(app.worker.argv), len(app.worker.outbox)),
            app.bridge and (app.bridge.job.state, sorted(app.bridge.open)))


def refuse_all(s, stage):
    before = snapshot(s.app)
    for (method, path) in ROUTES:
        for why, (auth, want) in BAD.items():
            status, body = call(s, method, path, auth, BODIES[path])
            print("%-6s %-4s %-8s %-26s %d %s" % (stage, method, path, why, status, body.decode()[:40]))
            assert (status, body) == (want, b"{}"), (stage, method, path, why)
    assert snapshot(s.app) == before, stage


def test_refusals_then_the_signed_in_story():
    s = serve(verify=verify)
    try:
        refuse_all(s, "empty")
        assert s.app.bridge is None
        assert call(s, "POST", "/ask", "Bearer " + OLGA, ASK)[0] == 200
        item = json.loads(call(s, "GET", "/state", "Bearer " + OLGA)[1])["open"][0]
        BODIES["/decide"]["id"] = item
        refuse_all(s, "held")
        # reading is not deciding, and another member of the same desktop may not approve her send
        for who, want in ((token("vic", "Viewer"), 403), (token("mel", "Member"), 409)):
            before = (s.app.bridge.job.state, len(s.app.worker.outbox), list(s.app.bridge.open))
            assert call(s, "GET", "/state", "Bearer " + who)[0] == 200
            assert call(s, "POST", "/decide", "Bearer " + who, BODIES["/decide"])[0] == want
            assert (s.app.bridge.job.state, len(s.app.worker.outbox), list(s.app.bridge.open)) == before
        assert call(s, "POST", "/ask", "Bearer " + token("vic", "Viewer"), ASK)[0] == 403
        assert call(s, "POST", "/decide", "Bearer " + OLGA, BODIES["/decide"])[0] == 200
        end = json.loads(call(s, "GET", "/state", "Bearer " + OLGA)[1])
        print("signed in:", end["job"]["state"], "sent", end["sent"], "chain", end["chain_ok"],
              [(e["type"], e["actor"]) for e in end["events"] if e["type"] in ("job.created", "decision.done")])
        assert (end["job"]["state"], end["sent"], end["chain_ok"]) == ("done", 1, True)
        assert s.app.bridge.job.asked_by == "lena"
        assert [e["actor"] for e in end["events"] if e["type"] in ("job.created", "decision.done")] == ["lena", "lena"]
        refuse_all(s, "done")
        assert call(s, "GET", "/nope", None)[0] == 401
        assert call(s, "GET", "/nope", "Bearer " + OLGA)[0] == 404
        assert call(s, "POST", "/state", "Bearer " + OLGA, {})[0] == 404
    finally:
        s.shutdown()


def test_a_server_given_no_verifier_admits_nobody():
    s = serve()
    try:
        for (method, path) in ROUTES:
            assert call(s, method, path, "Bearer " + OLGA, BODIES[path])[0] == 401
        assert s.app.bridge is None
    finally:
        s.shutdown()
