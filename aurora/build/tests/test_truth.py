"""The paint law: a window's content is painted only if an AURORA renderer drew it."""
import os, re
from aurora_slice import truth

SLICE = os.path.dirname(truth.__file__)
def read(name):
    with open(os.path.join(SLICE, name), encoding="utf-8") as f:
        return f.read()

def test_the_allow_list_is_exactly_what_the_renderers_draw():
    css = read("truth.css")
    allowed = set(re.findall(r'data-live="([a-z]+)"', css))
    team = read("team.js")
    drawn = set(re.findall(r'data-live="([a-z]+)"', read("bridge.js"))) | set(re.findall(r"page\('([a-z]+)'", team))
    drawn |= set(re.findall(r"dataset\.live='([a-z]+)'", read("settings_screen.js")))
    drawn |= set(re.findall(r"dataset\.live='([a-z]+)'", read("truth.js")))
    drawn |= set(re.findall(r'data-live="([a-z]+)"', read("admin_screen.js")))
    if 'data-live="${app}"' in read("places_screen.js"):   # one renderer for three windows
        drawn |= {"inbox", "calendar", "files"}
    places = read("places_screen.js")               # projects, the unbacked windows, and search draw too
    drawn |= set(re.findall(r'data-live="([a-z]+)"', places)) | set(re.findall(r"dataset\.live='([a-z]+)'", places))
    none = places[places.index("const NONE="):]
    drawn |= set(re.findall(r"\b([a-z]+):\['", none[:none.index("};")]))
    assert drawn - allowed == set() and allowed - drawn - {"huddles", "status"} == set()

def test_the_mockup_cannot_claim_to_be_live():
    assert "data-live=" not in read("mockup.html")

def test_the_page_gets_the_rule_and_the_script_once():
    html = truth.page(b"<html><body><script>{\nx\n}\n\n</script></body></html>")
    assert html.count(b"Paint law") == 1 and html.count(b"aur-home'") == 1 and html.index(b"Paint law") > html.index(b"aur-home'")
