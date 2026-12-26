"""Every literal emit site in the mockup: [line, event, payload expression]. Usage: mockup_sites.py <mockup.html>"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mockup_emits import CALL

def sites(t):
    out = []
    for m in CALL.finditer(t):
        i = j = m.end(); depth, q = 1, ""
        while depth:
            c = t[j]
            if q:
                if c == "\\": j += 1
                elif c == q: q = ""
            elif c in "'\"`": q = c
            elif c in "([{": depth += 1
            elif c in ")]}": depth -= 1
            j += 1
        line = t.count("\n", 0, m.start()) + 1
        out += [[line, n, t[i:j-1].lstrip(", ")] for n in m.groups() if n]
    return out

def demo_table(t):
    """The text of the mockup's DEMO object: payloads sent by the demo commands through AUR.emit(k,d)."""
    i = t.index("const DEMO={") + len("const DEMO=")
    return t[i:t.index("\n };", i) + 3]

if __name__ == "__main__":
    t = open(sys.argv[1]).read()
    print(json.dumps(demo_table(t) if sys.argv[2:] == ["--demo"] else sites(t)))
