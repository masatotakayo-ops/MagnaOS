"""The notice Decide shows for a service that does not answer, and where an approved mail goes."""
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import pytest
from aurora_slice import mail, outage

class Clock:
    t = 1000.0
    def __call__(self):
        return self.t

def watch():
    ok, clock = {"buzz": True, "livekit": True}, Clock()
    def probe(name):
        def run():
            if not ok[name]:
                raise ConnectionError("refused")
        return run
    return outage.Watch({n: probe(n) for n in ok}, clock), ok, clock

def test_two_failures_show_it_and_one_answer_clears_it():
    w, ok, clock = watch()
    ok["buzz"] = False
    w.ask("buzz"); w.ask("livekit")
    assert w.down() == []                                   # one miss is not an outage
    clock.t += 5
    w.ask("buzz")
    assert [(o["service"], o["title"], o["since"]) for o in w.down()] == [("buzz", "Buzz cannot be reached", 1000)]
    ok["buzz"] = True
    w.ask("buzz")
    assert w.down() == []
    ok["buzz"] = False
    w.ask("buzz")
    assert w.down() == []                                   # the count starts again

def test_a_probe_that_never_comes_back_is_an_outage():
    w, _ok, clock = watch()
    release, started = threading.Event(), threading.Event()
    w.probes["buzz"] = lambda: (started.set(), release.wait(10))
    t = threading.Thread(target=w.ask, args=("buzz",)); t.start(); started.wait(5)
    assert w.down() == []
    clock.t += outage.STALE + 1
    assert [o["service"] for o in w.down()] == ["buzz"]     # read while the probe still hangs
    release.set(); t.join()
    assert w.down() == []

def test_the_words_keep_the_brand_rules():
    for title, body in outage.TEXT.values():
        for text in (title, body):
            assert "\u2014" not in text and "/" not in text

def test_mail_is_kept_only_when_it_was_delivered(monkeypatch):
    sent = []
    monkeypatch.delenv("AURORA_MAIL_URL", raising=False)
    mail.outlet(sent)({"to": "a@b.test", "body": "x"})
    assert sent == [{"to": "a@b.test", "body": "x"}]
    monkeypatch.setenv("AURORA_MAIL_URL", "http://127.0.0.1:1/mail")
    try:
        mail.outlet(sent)({"to": "a@b.test", "body": "y"})
    except OSError:
        pass
    assert len(sent) == 1

def test_a_probe_reads_any_answer_below_500_as_there():
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass
        def do_GET(self):
            self.send_response(int(self.path[1:]))
            self.send_header("Content-Length", "0")
            self.end_headers()
    s = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    url = "http://127.0.0.1:%d/" % s.server_port
    for code in (200, 404):
        outage.http_probe(url + str(code))()
    with pytest.raises(ConnectionError):
        outage.http_probe(url + "503")()
    s.shutdown(); s.server_close()
    with pytest.raises(OSError):
        outage.http_probe(url + "200")()

def test_an_air_gapped_probe_makes_no_call_and_records_no_refusal(monkeypatch):
    from aurora_slice import egress
    refusals, asked = [], []
    monkeypatch.setattr(egress, "_process", (lambda: True, refusals.append))
    monkeypatch.setattr(outage.urllib.request, "urlopen", lambda *a, **k: asked.append(a))
    with pytest.raises(ConnectionError):
        outage.http_probe("http://outside.example:11434/alive")()
    assert (asked, refusals) == ([], [])

def test_what_an_approval_covers_is_readable_and_complete():
    from aurora_slice.core import plain
    text = plain({"slug": "line-two", "plan": [{"kind": 9007, "tags": [["name", "Line two"]]}], "amount": 0})
    assert all(word in text for word in ("line-two", "9007", "name, Line two", "amount: 0"))
    assert not set(text) & set('{}[]"')
