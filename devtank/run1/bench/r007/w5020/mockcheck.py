"""Compare the keys of every literal emit call in the mockup with the typed shapes (keys only, not types)."""
import json, re, sys
mock = open(sys.argv[1]).read(); P = json.load(open(sys.argv[2]))
def top_keys(s):               # s starts at "{"
    depth, part, parts, q = 0, "", [], None
    for i, c in enumerate(s):
        if q:
            part += c
            if c == q and s[i-1] != "\\": q = None
            continue
        if c in "'\"`": q = c
        if c in "{[(":
            depth += 1
            if depth == 1: continue
        if c in "}])":
            depth -= 1
            if depth == 0: parts.append(part); break
        if c == "," and depth == 1: parts.append(part); part = ""; continue
        part += c
    return {re.match(r"\s*([A-Za-z_]\w*)", p).group(1) for p in parts if re.match(r"\s*[A-Za-z_]", p)}
ok, bad = 0, []
for m in re.finditer(r"""(?:\bAUR\.emit|\bev|\bE)\(\s*(on\?'airgap\.on':'airgap\.off'|'[a-z]+\.[a-z]+')\s*,\s*(?=\{)""", mock):
    keys = top_keys(mock[m.end():])
    for name in re.findall(r"'([a-z]+\.[a-z]+)'", m.group(1)):
        shapes = P.get(name, [])
        if any({k for k in s if not k.endswith("?")} <= keys <= {k.rstrip("?") for k in s} for s in shapes): ok += 1
        else: bad.append("line %d %s sends {%s}" % (mock[:m.start()].count("\n") + 1, name, ", ".join(sorted(keys))))
print("call sites matching a typed shape: %d of %d" % (ok, ok + len(bad))); print(*bad, sep="\n")
