"""SPDX expression -> the class AURORA must live with. OR: best choice. AND: worst part."""
import re
RANK = ["permissive", "weak", "model", "strong", "network", "restricted", "unknown"]
PERM = re.compile(r"^(MIT(-0)?|Apache-(1\.1|2\.0)|BSD-.*|0BSD|ISC|Zlib|Unlicense|CC0-1\.0|BSL-1\.0|Unicode-.*|CC-BY-[34]\.0|OFL-1\.1|MIT-CMU|OpenSSL|BlueOak-1\.0\.0|Python-2\.0|PSF-2\.0|WTFPL|NCSA|curl|CDLA-Permissive-2\.0|bzip2-1\.0\.6|W3C.*|libpng.*|HPND.*|X11|Artistic-2\.0|AFL-2\.1)$")
def one(x):
    if PERM.match(x): return 0
    if re.match(r"^(MPL|LGPL|EPL|CDDL|CPL)-", x): return 1
    if x.startswith("AGPL-"): return 4
    if x.startswith("GPL-"): return 3
    if re.match(r"^(SSPL|BUSL|Elastic|CC-BY-NC|CC-BY-ND|PolyForm)", x) or x == "LicenseRef-SustainableUse": return 5
    return 6
def rank(expr):
    t = re.findall(r"\(|\)|[^\s()]+", (expr or "").replace("/", " OR "))
    i = 0
    def OR():
        nonlocal i
        v = AND()
        while i < len(t) and t[i].upper() == "OR": i += 1; v = min(v, AND())
        return v
    def AND():
        nonlocal i
        v = ATOM()
        while i < len(t) and t[i].upper() == "AND": i += 1; v = max(v, ATOM())
        return v
    def ATOM():
        nonlocal i
        if i >= len(t): return 6
        x = t[i]; i += 1
        if x == "(":
            v = OR(); i += 1; return v
        v = one(x.rstrip("+"))
        if i < len(t) and t[i].upper() == "WITH":      # linking exceptions only ever loosen; keep the base class
            i += 2
        return v
    v = OR()
    return RANK[v if i >= len(t) else 6]
