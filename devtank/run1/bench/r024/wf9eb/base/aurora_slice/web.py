"""What a browser needs from the stack and nothing else: fonts served locally, a sign-in page that
holds no data, the sign-in cookie, and the rule that the page may talk to this stack only."""
import json, os, re, urllib.error, urllib.parse, urllib.request
from http.cookies import CookieError, SimpleCookie

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")
# The browser refuses any outside host, also one a later screen adds by mistake.
CSP = ("default-src 'self' data: blob:; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; "
       "connect-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
# Latin and latin-ext only. Inter in 500 and 600 (brand rule), DM Mono for data.
RANGES = {"latin": "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,"
                   "U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD",
          "latin-ext": "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1D00-1DBF,U+1E00-1E9F,"
                       "U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF"}
FACES = [(fam, slug, w, sub) for fam, slug, ws in (("Inter", "inter", (500, 600)), ("DM Mono", "dm-mono", (400, 500)))
         for w in ws for sub in RANGES]
FILES = {"%s-%s-%d-normal.woff2" % (slug, sub, w) for _f, slug, w, sub in FACES}
FONT_CSS = "".join("@font-face{font-family:'%s';font-style:normal;font-weight:%d;font-display:swap;"
                   "src:url(/fonts/%s-%s-%d-normal.woff2) format('woff2');unicode-range:%s}\n"
                   % (fam, w, slug, sub, w, RANGES[sub]) for fam, slug, w, sub in FACES).encode()
OUTSIDE = (b"fonts.googleapis.com", b"fonts.gstatic.com")
LINK = b'<link rel="stylesheet" href="/fonts/fonts.css">'

def font(path):
    """(bytes, content type) for a font path, else None. Only names on the list are read."""
    name = path[len("/fonts/"):] if path.startswith("/fonts/") else None
    if name == "fonts.css":
        return FONT_CSS, "text/css"
    if name in FILES:
        with open(os.path.join(HERE, name), "rb") as f:
            return f.read(), "font/woff2"
    return None

def localise(html):
    """The served copy of the mockup: every outside font address points at this stack."""
    html = re.sub(rb'<link rel="preconnect"[^>]*fonts\.g[^>]*>\s*', b"", html)
    html, n = re.subn(rb'<link href="https://fonts\.googleapis\.com/[^"]*" rel="stylesheet">',
                      b'<link rel="icon" href="data:,">' + LINK, html)
    if n != 1:
        raise RuntimeError("the mockup's font link to replace was not found")
    html = re.sub(rb"https://fonts\.googleapis\.com/css2\?[^'\"]*", b"/fonts/fonts.css", html)
    for host in OUTSIDE:
        if host in html:
            raise RuntimeError("an outside font host is left in the page: " + host.decode())
    return html

# ---- artwork the mockup asks for and the spec bundle does not contain (STAND-INS, deploy/STANDINS.md)
ARTWORK = ("logo.png", "logo_dark.png", "glyph.png", "humain_layers.jpg", "humain_voice.jpg")
BLANK = b'<svg xmlns="http://www.w3.org/2000/svg" width="96" height="24" viewBox="0 0 96 24"/>'
BOX = (b'<svg xmlns="http://www.w3.org/2000/svg" width="96" height="24" viewBox="0 0 96 24"><rect x="1" y="1" '
       b'width="94" height="22" rx="6" fill="none" stroke="#888" stroke-dasharray="4 3"/></svg>')

def artwork(path):
    """A visible dashed box for a logo, an empty picture for scene art. Only names on the list."""
    name = path[1:]
    if name not in ARTWORK:
        return None
    return (BLANK if name.startswith("humain_") else BOX), "image/svg+xml"

# ---- the sign-in cookie
ACCESS, REFRESH = "aurora_token", "aurora_refresh"

def cookie(headers, name):
    try:
        got = SimpleCookie(headers.get("Cookie", "")).get(name)
    except CookieError:
        return ""
    return got.value if got else ""

def bearer(headers):
    """The token a request carries. An Authorization header, even a bad one, wins over the cookie."""
    if headers.get("Authorization") is not None:
        scheme, _, tok = headers["Authorization"].partition(" ")
        return tok if scheme == "Bearer" else ""
    return cookie(headers, ACCESS)

def is_browser(headers):
    return headers.get("Authorization") is None and "text/html" in headers.get("Accept", "")

def grant(url, form):
    """Ask Keycloak for tokens. None when Keycloak says no."""
    try:
        with urllib.request.urlopen(url, urllib.parse.urlencode(dict(form, client_id="aurora")).encode(),
                                    timeout=20) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code in (400, 401):
            return None
        raise

def cookies(tokens):
    """Set-Cookie values: no script can read them, no other site can send them. None: sign out.
    STAGING is plain HTTP, so no Secure flag; the server build adds TLS and the flag."""
    rows = ((ACCESS, tokens and tokens["access_token"], "/"), (REFRESH, tokens and tokens.get("refresh_token"), "/signin"))
    return ["%s=%s; Path=%s; HttpOnly; SameSite=Strict%s" % (n, v or "", p, "" if v else "; Max-Age=0")
            for n, v, p in rows]

# The signed-in page renews its token; a refused renewal goes back to the sign-in page.
RENEW = (b"<script>setInterval(()=>fetch('/signin/renew',{method:'POST',headers:{'Content-Type':'application/json'},"
         b"body:'{}'}).then(r=>{if(r.status===401)location.replace('/')}),120000)</script>")

SIGNIN = b"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Sign in to AURORA</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="data:,">""" + LINK + b"""
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#0b0d12;color:#eef0f4;font:500 15px Inter,sans-serif}
form{display:grid;gap:12px;width:280px}h1{font:600 22px Inter,sans-serif;margin:0 0 4px}
input,button{font:500 15px Inter,sans-serif;padding:10px 12px;border-radius:8px;border:1px solid #333a48;background:#141821;color:inherit}
button{font-weight:600;background:#eef0f4;color:#0b0d12;cursor:pointer}p{margin:0;min-height:20px;color:#ff9a9a}</style></head><body>
<form id="f"><h1>Sign in to AURORA</h1><input name="username" placeholder="User name" aria-label="User name" autocomplete="username" required>
<input name="password" type="password" placeholder="Password" aria-label="Password" autocomplete="current-password" required>
<button type="submit">Sign in</button><p id="why" role="alert"></p></form>
<script>f.onsubmit=async e=>{e.preventDefault();why.textContent='';
const r=await fetch('/signin',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.fromEntries(new FormData(f)))});
if(r.ok)location.replace('/');else why.textContent=(await r.json()).error;};</script></body></html>"""
