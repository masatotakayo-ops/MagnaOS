#!/usr/bin/env python3
# lexcheck.py: the voice model skips, without any warning, every word that is not in its word list (lexicon).
# This check runs before the voice is recorded. For each narration word that is missing it tries to build the
# pronunciation from words that are there (plural, possessive, -ed, -ing, two words joined) and adds it to the
# model's word list. A word it cannot build stops the build: add it by hand to lexicon-extra.txt, or reword the sentence.
import json, os, re, sys
M = "tts/kokoro-multi-lang-v1_0"; LEX = os.environ.get("LEX", f"{M}/lexicon-us-en.txt"); EXTRA = "lexicon-extra.txt"
if not os.path.exists(LEX): print("lexcheck: no voice model here, skipped"); sys.exit(0)
lex = {}
for ln in open(LEX, encoding="utf-8"):
    p = ln.split(None, 1)
    if len(p) == 2: lex.setdefault(p[0].lower(), p[1].strip())
new = {}
if os.path.exists(EXTRA):                              # hand-written entries: "word ph ph ph", one per line, # for comments
    for ln in open(EXTRA, encoding="utf-8"):
        p = ln.split("#")[0].split(None, 1)
        if len(p) == 2 and p[0].lower() not in lex: new[p[0].lower()] = p[1].strip()
SIB, VLESS = {"s", "z", "ʃ", "ʒ", "ʧ", "ʤ"}, {"p", "t", "k", "f", "θ"}
def known(w): return lex.get(w) or new.get(w)
def plural(ph): l = ph.split()[-1]; return ph + (" ᵻ z" if l in SIB else " s" if l in VLESS else " z")
def past(ph): l = ph.split()[-1]; return ph + (" ᵻ d" if l in ("t", "d") else " t" if l in VLESS | {"s", "ʃ", "ʧ"} else " d")
def derive(w):
    if w.endswith("'s") and known(w[:-2]): return plural(known(w[:-2]))
    if w.endswith("s'") and known(w[:-1]): return known(w[:-1])
    if w.endswith("ies") and known(w[:-3] + "y"): return plural(known(w[:-3] + "y"))
    if w.endswith("es") and known(w[:-2]) and not known(w[:-1]): return plural(known(w[:-2]))
    if w.endswith("s") and known(w[:-1]): return plural(known(w[:-1]))
    if w.endswith("ed"):
        for b in (w[:-2], w[:-1], w[:-3] if len(w) > 4 and w[-3] == w[-4] else ""):
            if b and known(b): return past(known(b))
    if w.endswith("ing"):
        for b in (w[:-3], w[:-3] + "e", w[:-4] if len(w) > 5 and w[-4] == w[-5] else ""):
            if b and known(b): return known(b) + " ɪ ŋ"
    for i in range(len(w) - 3, 2, -1):                 # two known words joined, longest first part first
        if known(w[:i]) and known(w[i:]): return known(w[:i]) + " " + known(w[i:])
    return None
S = json.load(open("segs.json")); words, digits, caps = set(), set(), set()
for s in S:
    t = s.get("say", "").replace("’", "'")
    words |= {w.lower().strip("'") for w in re.findall(r"[A-Za-z][A-Za-z']*", t)}
    digits |= set(re.findall(r"\S*\d\S*", t))
    caps |= {w for w in re.findall(r"\b[A-Z]{2,5}\b", t)}   # "US" is read as the word "us"; write "U S" and let the caption show US
missing = []
for w in sorted(words):
    if not w or known(w): continue
    ph = derive(w)
    if ph: new[w] = ph
    else: missing.append(w)
if new:
    with open(LEX, "a", encoding="utf-8") as f:
        for w, ph in sorted(new.items()): f.write(f"{w} {ph}\n")
    print("lexcheck: added to the voice word list:", ", ".join(sorted(new)))
if digits: print("lexcheck: WARNING, written numbers are spoken unreliably; spell them out in words:", ", ".join(sorted(digits)))
if caps:                                               # a warning, not a stop: some ("AI") are said correctly, some ("US" -> "us") are not
    print("lexcheck: WARNING, letter names written as one word may be read as a word:", ", ".join(sorted(caps)))
    print("  Listen to each, or write the letters apart in segs.json ('U S', 'M R I') or use the full words.")
if missing:
    print("lexcheck: STOP. The voice would skip these words:", ", ".join(missing))
    print(f"  Add each to {EXTRA} as 'word ph ph ph' (copy the sounds of a similar word from {LEX}), or reword the sentence.")
    sys.exit(1)
print(f"lexcheck: all {len(words)} narration words are in the voice word list")
