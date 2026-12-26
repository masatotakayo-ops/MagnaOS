"""Every event the mockup emits with the top-level keys of its payload (static read, no run).
Usage: mockup_emits.py <mockup.html>  -> prints JSON {event: [[line, [keys]|null], ...]}"""
import json, re, sys
CALL = re.compile(r"""(?:\bAUR\.emit|\bemit|\bE|\bev)\(\s*(?:[^,()'"]*\?\s*)?['"]([a-z]+\.[a-z]+)['"](?:\s*:\s*['"]([a-z]+\.[a-z]+)['"])?\s*""")

def split_top(s, start):
    """s[start] is '{'. Return the top-level comma parts of that object."""
    depth, parts, cur, i, q = 0, [], "", start, ""
    while i < len(s):
        c = s[i]
        if q:
            cur += c
            if c == "\\": cur += s[i+1]; i += 1
            elif c == q: q = ""
        elif c in "'\"`": q = c; cur += c
        elif c in "{[(":
            depth += 1
            if depth > 1: cur += c
        elif c in "}])":
            depth -= 1
            if depth == 0: parts.append(cur); return parts
            cur += c
        elif c == "," and depth == 1: parts.append(cur); cur = ""
        else: cur += c
        i += 1
    return parts

def emits(text):
    out = {}
    for m in CALL.finditer(text):
        rest = m.end()
        keys = None
        if text[rest:rest+1] == ")": keys = []
        elif text[rest:rest+1] == ",":
            j = rest + 1
            while text[j] == " ": j += 1
            if text[j] == "{":
                keys = [re.split(r"\s*:", p.strip())[0].strip("'\"") for p in split_top(text, j) if p.strip()]
        line = text.count("\n", 0, m.start()) + 1
        for n in filter(None, m.groups()): out.setdefault(n, []).append([line, keys])
    return out

if __name__ == "__main__":
    from mockup_fix import fix
    print(json.dumps(emits(fix(open(sys.argv[1]).read())), sort_keys=True))
