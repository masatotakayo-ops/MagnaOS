# python3 codes.py <base> <password> up|down|back : expected status codes are named first, then asserted.
import sys, urllib.request, urllib.error, urllib.parse
base, pw, phase = sys.argv[1:4]
class Stay(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): return None
op = urllib.request.build_opener(Stay)
def call(path, data=None, headers={}):
    try:
        r = op.open(urllib.request.Request(base + path, data, headers), timeout=20); return r.status, r.headers
    except urllib.error.HTTPError as e:
        return e.code, e.headers
def signin(password, extra={}):
    return call("/signin", urllib.parse.urlencode({"username": "lena", "password": password}).encode(), extra)
html = {"Accept": "text/html"}
bad = 0
def check(name, want, got):
    global bad
    bad += want != got
    print("PASS" if want == got else "FAIL", phase, name, "want", want, "got", got)
keep = sys.argv[4] if len(sys.argv) > 4 else None
if phase == "up":
    check("api GET / no token", 401, call("/")[0])
    check("api GET /state no token", 401, call("/state")[0])
    check("browser GET / no token", 303, call("/", headers=html)[0])
    check("GET /signin", 200, call("/signin")[0])
    check("font", 200, call("/fonts/inter-latin-500-normal.woff2")[0])
    check("font name not listed", 401, call("/fonts/../server.py")[0])
    check("stand-in logo", 200, call("/logo.png")[0])
    check("wrong password", 401, signin("nope")[0])
    check("cross-site sign-in", 403, signin(pw, {"Origin": "http://evil.example"})[0])
    check("foreign Host", 403, signin(pw, {"Host": "evil.example"})[0])
    code, h = signin(pw); check("right password", 303, code)
    cookie = h["Set-Cookie"]
    check("cookie HttpOnly and Strict", True, "HttpOnly" in cookie and "SameSite=Strict" in cookie)
    c = {"Cookie": cookie.split(";")[0]}
    check("GET / with cookie", 200, call("/", headers={**c, **html})[0])
    check("POST /ask as form with cookie", 403, call("/say", b"text=hi", c)[0])
    check("tampered cookie", 401, call("/state", headers={"Cookie": c["Cookie"][:-6] + "AAAAAA"})[0])
    check("bad bearer beats good cookie", 401, call("/state", headers={**c, "Authorization": "Bearer x"})[0])
    open(keep, "w").write(c["Cookie"])
elif phase == "down":
    check("sign-in while Keycloak is down", 503, signin(pw)[0])
    check("sign-in again while down", 503, signin(pw)[0])
    check("old cookie still reads", 200, call("/state", headers={"Cookie": open(keep).read()})[0])
else:
    check("sign-in after Keycloak is back", 303, signin(pw)[0])
sys.exit(1 if bad else 0)
