"""The brand law over a walk. python3 -B score.py <walk.json> [-v]"""
import json, os, re, sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from aurora_slice import brand
OUR = ("Inter", "DM Mono")
ARABIC = re.compile("[\u0600-\u06ff]")
def slash(t):
    for tok in re.split(r"\s+(?!/)(?<!/ )", t):
        if "/" not in tok: continue
        if re.search(r"://|^[~./$]|/.*/|\.\w{1,5}\b|@|[=_{}<>]|\d", tok): continue      # address, path, date, ratio
        if re.search(r"[^\W\d]\s*/\s*[^\W\d]", tok): return True
    return False
W = r"[\w'-]+(?: [\w'-]+){0,3}"
OXF = re.compile(r"\b" + W + ", " + W + r" (?:and|or) [\w'-]+")

CARD = re.compile(r", [^,]+, from (?:Umbrel|Coolify|Runtipi|CasaOS|YunoHost)$")   # "Name, category, from source": not a list
TILE = re.compile(r"^[^,]+, (?:working|waiting|held|paused|idle|done), [^,]+$")   # live wall "Name, state, task"

def uncovered(t):
    """Letters no served face holds. The computed style still says Inter for them, so only this sees it.
    Arabic is left out: Inter has no Arabic, and a system face draws it (stated gap)."""
    spans = [(int(a, 16), int(b or a, 16)) for a, b in re.findall(r"U\+([0-9A-F]+)(?:-([0-9A-F]+))?", ",".join(brand.RANGES))]
    return "".join(sorted({c for c in t if c.isalpha() and not ARABIC.search(c) and not any(a <= ord(c) <= b for a, b in spans)}))

def score(res):
    v = {k: {} for k in ("outside", "console", "family", "weight", "emdash", "slash", "oxford", "glyph")}
    for u in res["outside"]: v["outside"][u] = "network"
    for e in res["errors"]: v["console"][e] = "console"
    for screen, rows in res["screens"].items():
        for r in rows:
            t = r["t"]
            if not t: continue
            where = "%s %s.%s" % (screen, r["tag"], r["cls"])
            if r["how"] in ("text", "placeholder") and re.search(r"\w", t) and not ARABIC.search(t):
                if r["f"] not in OUR: v["family"].setdefault((r["f"], t[:60]).__repr__(), where)
                if r["f"] == "Inter" and r["w"] not in ("500", "600"): v["weight"].setdefault((r["w"], t[:60]).__repr__(), where)
            if r["f"] == "Inter" and uncovered(t): v["glyph"].setdefault(uncovered(t), where)
            if "\u2014" in t: v["emdash"].setdefault(t[:90], where)
            if r["f"] != "DM Mono" and r["tag"] not in ("code", "pre", "kbd") and slash(t): v["slash"].setdefault(t[:90], where)
            if OXF.search(t) and not CARD.search(t) and not TILE.search(t): v["oxford"].setdefault(t[:140], where)
    return v

if __name__ == "__main__":
    res = json.load(open(sys.argv[1])); v = score(res)
    print("screens", len(res["screens"]), "strings", sum(map(len, res["screens"].values())))
    for k, d in v.items():
        print(k, len(d))
        if "-v" in sys.argv:
            for t, w in list(d.items())[:60]: print("    ", t, " @", w)
