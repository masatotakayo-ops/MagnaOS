"""The served interface (lab check L1) without Docker: what the page may ask for, and the sign-in cookie."""
import os, re, threading, time, urllib.request
import pytest
from aurora_slice import server, web
from test_slice import CFG

MOCKUP = os.path.join(server.HERE, "mockup.html")

def test_the_served_page_names_no_outside_font_host():
    html = server.page(MOCKUP)
    assert not any(h in html for h in web.OUTSIDE)
    assert html.count(b'href="/fonts/fonts.css"') == 1 and b"l.href='/fonts/fonts.css'" in html
    assert b'<link rel="icon" href="data:,">' in html          # else the browser asks for /favicon.ico

def test_a_font_host_left_over_is_refused():
    link = b'<link href="https://fonts.googleapis.com/css2?f=x" rel="stylesheet">'
    with pytest.raises(RuntimeError, match="outside font host is left"):
        web.localise(link + b"<style>@import url(https://fonts.gstatic.com/a)</style>")
    with pytest.raises(RuntimeError, match="font link to replace was not found"):
        web.localise(b"<html></html>")

def test_every_face_is_a_real_local_font_and_inter_is_500_and_600_only():
    css = web.font("/fonts/fonts.css")[0].decode()
    names = re.findall(r"url\(/fonts/([^)]+)\)", css)
    assert len(names) == 8 and all(web.font("/fonts/" + n)[0][:4] == b"wOF2" for n in names)
    assert set(re.findall(r"'Inter';font-style:normal;font-weight:(\d+)", css)) == {"500", "600"}
    for bad in ("/fonts/../web.py", "/fonts/OFL-Inter.txt", "/fonts/", "/web.py"):
        assert web.font(bad) is None and web.artwork(bad) is None

def test_the_page_may_reach_this_stack_only():
    rules = dict(r.split(" ", 1) for r in web.CSP.split("; "))
    assert rules["connect-src"] == "'self'" and rules["default-src"] == "'self' data: blob:"
    assert "http" not in web.CSP and "*" not in web.CSP

def test_fonts_and_artwork_need_no_sign_in_and_the_page_still_does():
    srv = server.make(0, CFG("story.json"))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        base = "http://127.0.0.1:%d" % srv.server_port
        for path in ["/fonts/fonts.css", "/logo.png", "/humain_voice.jpg"]:
            with urllib.request.urlopen(base + path) as r:
                assert r.status == 200 and r.headers["Content-Security-Policy"] == web.CSP
        for path in ["/", "/state"]:
            with pytest.raises(urllib.error.HTTPError) as e:
                urllib.request.urlopen(base + path)
            assert e.value.code == 401
    finally:
        srv.shutdown()

def test_sign_in_cookie():
    tokens = {"access_token": "A", "refresh_token": "R"}
    set_ = web.cookies(tokens)
    assert set_ == ["aurora_token=A; Path=/; HttpOnly; SameSite=Strict",
                    "aurora_refresh=R; Path=/signin; HttpOnly; SameSite=Strict"]
    assert all(c.endswith("Max-Age=0") for c in web.cookies(None))
    jar = {"Cookie": "aurora_token=A"}
    assert web.bearer(jar) == "A"
    assert web.bearer(dict(jar, Authorization="Bearer B")) == "B"
    assert web.bearer(dict(jar, Authorization="Basic B")) == ""      # a bad header never falls back
    assert web.is_browser({"Accept": "text/html,*/*"}) and not web.is_browser({"Accept": "*/*"})
    assert not web.is_browser({"Accept": "text/html", "Authorization": "Bearer B"})

def test_the_sign_in_page_holds_no_data_and_keeps_the_copy_rules():
    text = re.sub(r"<style>.*?</style>|<script>.*?</script>|<[^>]+>", " ", web.SIGNIN.decode(), flags=re.S)
    assert "\u2014" not in text and "/" not in text
    assert b"fonts.g" not in web.SIGNIN and b"/fonts/fonts.css" in web.SIGNIN
    assert not re.search(rb"font(-weight)?:\s*(400|700|bold|normal)", web.SIGNIN)
