"""The other windows' Arabic is data beside the one translator: brand copy, load order, and toast titles."""
import json, os, re

from aurora_slice import brand

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "aurora_slice")
JS = open(os.path.join(SRC, "arabic_windows.js"), encoding="utf-8").read()
A = JS.index("window.AURORA_AR_MORE={d:") + len("window.AURORA_AR_MORE={d:")
B = JS.index(",\np:", A)
D, P = json.loads(JS[A:B]), json.loads(JS[B + 4:JS.index("};\nwindow.AURORA_AR_KEEP")])


def test_copy_keeps_the_brand_rules():
    words = list(D.values()) + [ar for _, ar in P]
    assert len(words) > 1500
    assert not [w for w in words if "\u2014" in w or re.search("[\u0600-\u06ff] */|/ *[\u0600-\u06ff]", w)]


def test_the_words_are_served_before_the_translator():
    served = brand.style()
    assert 0 < served.find(b"window.AURORA_AR_MORE=") < served.find(b"window.AURORA_LANG=")
    engine = open(os.path.join(SRC, "arabic.js"), encoding="utf-8").read()
    assert "for(const k in MORE.d)" in engine and "P.push([new RegExp(rx)" in engine


def test_fixed_toast_titles_have_arabic():
    page = open(os.path.join(SRC, "mockup.html"), encoding="utf-8").read()
    base = open(os.path.join(SRC, "arabic.js"), encoding="utf-8").read()
    titles = set(re.findall(r"(?<![\w.])toast\('([^'\\]+)',", page))
    assert len(titles) > 70
    assert not sorted(t for t in titles if t not in D and "'%s':" % t not in base
                      and not any(re.search(rx, t) for rx, _ in P))
