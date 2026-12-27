"""The brand law over what is served: the rules of aurora_slice/brand.py, at the door and in the browser."""
import http.client, json, os, re, shutil, sys, threading
import pytest
from aurora_slice import brand, server

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "brand")
sys.path.insert(0, TOOLS)
import score  # noqa: E402

OK = os.path.join(TOOLS, "oxford_ok.json")
MOCKUP = os.path.join(server.HERE, "mockup.html")

def test_served_page_names_no_outside_font_and_holds_no_unfixed_copy():
    html = server.page(MOCKUP)
    assert not re.search(rb"fonts\.(googleapis|gstatic)\.com[^\n]{0,80}rel=.stylesheet", html)
    assert not re.search(rb"<link[^>]+https?://", html)
    written = [m[2] for m in brand.WEIGHT.finditer(html.replace(brand.style(), b""))]
    assert written and set(written) == {b"500", b"600"}, sorted(set(written))
    for old, new in brand.FIXES:
        assert old.encode() not in html, old

def test_a_fix_that_no_longer_applies_stops_the_server(monkeypatch):
    monkeypatch.setattr(brand, "FIXES", brand.FIXES + (("no such copy", "x"),))
    with pytest.raises(RuntimeError):
        server.page(MOCKUP)

JUNK = ["/fonts/", "/fonts", "/fonts/x.woff2", "/fonts/../server.py", "/fonts/..%2fserver.py", "/fonts//etc/passwd",
        "/fonts/OFL-inter.txt", "/fonts/inter-latin.woff2/..", "/Fonts/inter-latin.woff2", "/fonts/inter-latin.woff2%00",
        "/state", "/", "/fonts/fonts/inter-latin.woff2"]   # "//fonts/..." is collapsed by http.server to the same named file

def test_only_the_named_fonts_are_served_without_sign_in():
    """One answer per attempt, and every answer that is not a named font is a refusal."""
    s = server.make()
    threading.Thread(target=s.serve_forever, daemon=True).start()
    def get(path, host=None):
        c = http.client.HTTPConnection("127.0.0.1", s.server_port, timeout=5)
        c.request("GET", path, headers={"Host": host} if host else {})
        r = c.getresponse()
        return r.status, r.read()
    try:
        answers = [get(p)[0] for p in JUNK]
        assert len(answers) == len(JUNK) and all(a in (401, 403, 404) for a in answers), list(zip(JUNK, answers))
        for name in brand.TYPES:
            status, body = get("/fonts/" + name)
            assert status == 200 and body == open(os.path.join(brand.FONTS, name), "rb").read()
            assert get("/fonts/" + name, "evil.example")[0] == 403
    finally:
        s.shutdown()

def test_every_screen_in_chromium_keeps_the_brand():
    if not (shutil.which("node") and os.path.isdir("/opt/node22/lib/node_modules/playwright")) \
            and not os.environ.get("PLAYWRIGHT_MODULE"):
        pytest.skip("Node Playwright is not here")
    import walk
    res = walk.walk()
    v = score.score(res)
    assert len(res["screens"]) >= 100, len(res["screens"])      # a walk that saw nothing passes nothing
    assert {f.rsplit(" ", 1)[0] for f in res["faces"]} == {"Inter 500", "Inter 600", "DM Mono 400"}, res["faces"]
    for rule in ("outside", "family", "weight", "emdash", "slash", "glyph"):
        assert v[rule] == {}, (rule, v[rule])
    new = sorted(t for t in v["oxford"] if t not in set(json.load(open(OK))))
    assert new == [], ("a list without its last comma, or a clause to add to oxford_ok.json", new)
