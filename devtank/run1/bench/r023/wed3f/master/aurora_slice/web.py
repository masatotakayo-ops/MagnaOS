"""What a browser needs from AURORA itself: local fonts, the content policy, and the sign-in page.
Nothing here reads data; the fonts and the sign-in page are the only things served before sign-in."""
import base64, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
LATIN = "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD"
EXT = "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF"
FACES = [(family, stem, weight, sub, span)
         for family, stem, weights in (("Inter", "inter", (500, 600)), ("DM Mono", "dm-mono", (400, 500)))
         for weight in weights for sub, span in (("latin", LATIN), ("latin-ext", EXT))]
FILES = {"%s-%s-%d-normal.woff2" % (stem, sub, weight) for _, stem, weight, sub, _ in FACES}
CSS = "".join("@font-face{font-family:'%s';font-weight:%d;font-display:swap;src:url(/fonts/%s-%s-%d-normal.woff2) "
              "format('woff2');unicode-range:%s}" % (family, weight, stem, sub, weight, span)
              for family, stem, weight, sub, span in FACES)
OUTSIDE_FONT_LINKS = re.compile(rb'<link[^>]*https://fonts\.(?:googleapis|gstatic)\.com[^>]*>\s*')
# The browser itself refuses an outside host, and says so in the console.
POLICY = ("default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; "
          "img-src 'self' data: blob:; media-src 'self' data: blob:; font-src 'self'; connect-src 'self' data:; "
          "frame-src 'self' data: blob:; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'self'")


OUTSIDE_SCRIPTED_FONT = re.compile(rb"l\.href='https://fonts\.googleapis\.com[^']*'; document\.head\.appendChild\(l\);")
# STAND-INS: the mockup names four pictures that are not in the repository (two logos, two backdrop layers).
MARK = (b"<svg xmlns='http://www.w3.org/2000/svg' width='72' height='24'><rect x='0' y='4' width='20' height='16' rx='4' fill='#E5372F'/>"
        b"<rect x='26' y='4' width='20' height='16' rx='4' fill='#1FA463'/><rect x='52' y='4' width='20' height='16' rx='4' fill='#2F6BE5'/></svg>")
BLANK = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==")
PICTURES = {"/logo.png": (MARK, "image/svg+xml"), "/logo_dark.png": (MARK, "image/svg+xml"),
            "/humain_layers.jpg": (BLANK, "image/png"), "/humain_voice.jpg": (BLANK, "image/png")}


def asset(path):
    """(bytes, type) for a font or a picture the page asks for, or None."""
    face = font(path)
    return (face, "font/woff2") if face is not None else PICTURES.get(path)


def local_fonts(html):
    """The page with its outside font links replaced by the fonts this server holds."""
    html, n = OUTSIDE_FONT_LINKS.subn(b"", html)
    if not n:
        raise RuntimeError("the outside font links were not found")
    html, n = OUTSIDE_SCRIPTED_FONT.subn(b"", html)
    if n != 1:
        raise RuntimeError("the font loaded by script was not found")
    return html.replace(b"<style>", b"<style>" + CSS.encode() + b"</style>\n<style>", 1)


def font(path):
    """The bytes for /fonts/<name>, or None. Only the listed names exist."""
    name = path[len("/fonts/"):]
    if not path.startswith("/fonts/") or name not in FILES:
        return None
    with open(os.path.join(FONTS, name), "rb") as f:
        return f.read()


def signin(problem=""):
    note = "<p role=alert>%s</p>" % problem if problem else ""
    return ("<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
            "<link rel=icon href='data:,'><title>Sign in to AURORA</title><style>" + CSS +
            "body{margin:0;min-height:100vh;display:grid;place-items:center;background:#0E1A2B;color:#fff;"
            "font:500 14px/1.5 Inter,system-ui,sans-serif}form{display:grid;gap:12px;width:280px}h1{font-weight:600;font-size:22px}"
            "label{display:grid;gap:4px}input,button{font:500 14px Inter,system-ui,sans-serif;padding:10px;border-radius:9px;border:0}"
            "button{font-weight:600;cursor:pointer}small{font:400 12px 'DM Mono',monospace;opacity:.7}</style>"
            "<form method=post action=/signin><h1>Sign in to AURORA</h1>" + note +
            "<label>Name<input name=username autocomplete=username required></label>"
            "<label>Password<input name=password type=password autocomplete=current-password required></label>"
            "<button>Sign in</button><small>Your company server</small></form>").encode()
