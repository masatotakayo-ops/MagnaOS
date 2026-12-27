"""Run inside the slice service (smoke.sh does it): what a browser meets on the running stack.
PASS or FAIL per line; the last line is PROBE-END."""
import json, os, re, sys, urllib.error, urllib.request
sys.path[:0] = ["/app", "/app/deploy/staging"]
from aurora_slice import web
from live_check import S, check, need

def get(path, headers={}, body=None, kind="application/json"):
    h = dict(headers)
    if body is not None:
        h["Content-Type"] = kind
    req = urllib.request.Request(S + path, None if body is None else json.dumps(body).encode(), h)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.headers, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read()

BROWSER = {"Accept": "text/html"}

def signin(password):
    return get("/signin", body={"username": "lena", "password": password})

def jar(headers):
    return "; ".join(c.split(";")[0] for c in headers.get_all("Set-Cookie"))

def door():
    code, h, page = get("/", BROWSER)
    need(code == 200 and page == web.SIGNIN and h["Content-Security-Policy"] == web.CSP, code)
    need(get("/")[0] == 401 and get("/state")[0] == 401, "a call without sign-in is not refused")
    need(get("/", dict(BROWSER, Host="evil.example"))[0] == 403, "another host name is served")
    for path in ("/fonts/inter-latin.woff2", "/fonts/DMMono-Regular.ttf", "/logo.png"):
        need(get(path)[0] == 200, path)
    return "sign-in page to a browser, 401 to calls, fonts local"

def wrong():
    code, h, out = signin("no")
    need(code == 401 and json.loads(out)["error"] == "sign-in refused: the user name or password is wrong", (code, out))
    need(all("Max-Age=0" in c for c in h.get_all("Set-Cookie")), "a cookie was set")
    body = {"username": "lena", "password": os.environ["PW"]}
    need(get("/signin", {}, body, "text/plain")[0] == 403, "a sign-in form from another site is taken")
    need(get("/signin", {"Host": "evil.example"}, body)[0] == 403, "another host name signs in")
    return "refusal names the rule"

def cookie():
    code, h, _ = signin(os.environ["PW"])
    need(code == 200, code)
    c = {"Cookie": jar(h)}
    code, _, page = get("/", dict(BROWSER, **c))
    need(code == 200 and b"window.SLICE" in page and web.RENEW in page, code)
    need(not re.search(rb"<link[^>]+https?://", page), "an outside link in the page")
    need(get("/board", c)[0] == 200 and get("/board")[0] == 401, "board")
    need(get("/state", c)[0] == 200, "state")
    need(get("/say", c, {"text": "status"}, "text/plain")[0] == 403, "a form from another site is taken")
    need(get("/state", dict(c, Authorization="Bearer x"))[0] == 401, "a bad header fell back to the cookie")
    code, h2, _ = get("/signin/renew", c, {})
    need(code == 200 and jar(h2) != jar(h), ("renew", code))
    need(get("/signin/renew", {}, {})[0] == 401, "renewed without a sign-in")
    code, h3, _ = get("/signout", c, {})
    need(code == 200 and all("Max-Age=0" in x for x in h3.get_all("Set-Cookie")), "sign-out kept a cookie")
    return "signed in by cookie, renewed, signed out"

if __name__ == "__main__":
    check("web: the door for a browser", door)
    check("web: a wrong password", wrong)
    check("web: the sign-in cookie", cookie)
    print("PROBE-END")
