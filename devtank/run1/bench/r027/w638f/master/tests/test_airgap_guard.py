"""The process-wide air-gap rule: any thread, any client, read at the moment of use."""
import socket, threading, urllib.request
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import egress

OUT = "192.0.2.1"          # documentation range: nothing answers, and nothing may be tried

@pytest.fixture
def guarded(monkeypatch):
    mode, seen = {"on": True}, []
    monkeypatch.setattr(egress, "_process", None)
    monkeypatch.delenv("AURORA_INSIDE", raising=False)
    egress.guard(lambda: mode["on"], seen.append)
    return mode, seen

def in_thread(fn):
    out = []
    def run():
        try:
            out.append(fn())
        except BaseException as e:
            out.append(e)
    t = threading.Thread(target=run)
    t.start()
    t.join(20)
    return out[0]

def tcp(host):
    with socket.socket() as s:
        s.settimeout(0.2)
        s.connect((host, 9))

def test_any_thread_is_refused_and_recorded(guarded):
    _, seen = guarded
    for call in (lambda: tcp(OUT), lambda: urllib.request.urlopen("http://%s/" % OUT, timeout=0.2),
                 lambda: socket.getaddrinfo("example.invalid", 80),
                 lambda: socket.socket(socket.AF_INET, socket.SOCK_DGRAM).sendto(b"x", (OUT, 9))):
        assert isinstance(in_thread(call), perm.Refused)
    assert seen == [OUT, OUT, "example.invalid", OUT]

def test_the_setting_is_read_at_each_connection(guarded):
    mode, seen = guarded
    mode["on"] = False
    assert not isinstance(in_thread(lambda: tcp(OUT)), perm.Refused)
    mode["on"] = True
    assert isinstance(in_thread(lambda: tcp(OUT)), perm.Refused) and seen == [OUT]

def test_a_setting_that_cannot_be_read_refuses(guarded):
    egress.guard(lambda: {}["gone"], guarded[1].append)
    assert isinstance(in_thread(lambda: tcp(OUT)), perm.Refused)

def test_only_named_services_count_as_inside(guarded, monkeypatch):
    real = socket.getaddrinfo
    monkeypatch.setattr(socket, "getaddrinfo", lambda h, *a, **k: [(2, 1, 6, "", ("192.0.2.7", 0))] if h == "buzz" else real(h, *a, **k))
    assert not egress.inside("192.0.2.7")
    monkeypatch.setenv("AURORA_INSIDE", "buzz")
    assert egress.inside("buzz") and egress.inside("192.0.2.7") and egress.inside("127.0.0.1")
    assert not egress.inside(OUT) and not egress.inside("buzz.example.com")

def test_the_engine_fence_uses_the_same_inside_rule(guarded, monkeypatch):
    """E0127: an approved send was refused because the engine counted only loopback as this server."""
    guarded[0]["on"] = False
    monkeypatch.setenv("AURORA_INSIDE", "stack-service.invalid")
    desktop = []
    with egress.fence(True, desktop.append):
        with pytest.raises(OSError):                       # allowed out to DNS, which has no such name
            socket.getaddrinfo("stack-service.invalid", 80)
        with pytest.raises(perm.Refused):
            tcp(OUT)
    assert desktop == [OUT] and guarded[1] == []

def test_the_model_service_forwards_outside_only_when_told_air_gap_is_off(guarded, monkeypatch):
    """The forwarding is another process: it takes the mode from each request and fails closed."""
    import importlib.util, json, os, urllib.error
    from http.server import ThreadingHTTPServer
    mode, seen = guarded
    slice_rule = egress._process
    spec = importlib.util.spec_from_file_location("staging_model", os.path.join(
        os.path.dirname(__file__), "..", "deploy", "staging", "model.py"))
    svc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(svc)                  # installs the service's own rule
    service_rule = egress._process
    monkeypatch.setattr(svc, "UP", "http://upstream.invalid:9")
    monkeypatch.setenv("AURORA_INSIDE", "")
    srv = ThreadingHTTPServer(("127.0.0.1", 0), svc.H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = "http://127.0.0.1:%d/api/generate" % srv.server_port
    def code(headers):
        try:
            urllib.request.urlopen(urllib.request.Request(url, b"{}", headers), timeout=10)
        except urllib.error.HTTPError as e:
            return e.code, json.load(e)
    try:
        for headers in ({}, {egress.HEADER: "on"}, {egress.HEADER: "yes"}):
            assert code(headers) == (451, {"outside": "upstream.invalid"})
        assert code({egress.HEADER: "off"})[0] == 503          # tried: the name does not resolve
        # both rules in one process here: the service's for its thread, the slice's for the caller
        def both():
            return (service_rule[0]() if threading.current_thread() is not caller else slice_rule[0]())
        caller = None
        def call():
            nonlocal caller
            caller = threading.current_thread()
            egress._process = (both, lambda h: (seen.append(h) if threading.current_thread() is caller
                                                else service_rule[1](h)))
            return egress.urlopen(url, b"{}", timeout=10)
        out = in_thread(call)
        assert isinstance(out, perm.Refused) and "upstream.invalid" in str(out) and seen == ["upstream.invalid"]
    finally:
        srv.shutdown()
        srv.server_close()
