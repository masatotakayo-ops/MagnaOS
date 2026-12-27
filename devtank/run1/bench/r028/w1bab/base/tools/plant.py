#!/usr/bin/env python3
"""Plants against analyze.py: in each feature, remove and reverse the line that satisfies each rule, in memory.
Prints caught and missed per rule. A plant counts only when it changed the text."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import analyze as A
ROOT = A.ROOT

def drop(word):  # remove every line that holds word
    return lambda t: "".join(l for l in t.splitlines(True) if word not in l)

def rep(old, new):
    return lambda t: t.replace(old, new)

def after(first, then):  # move the lines holding `first` below the last line holding `then`
    def f(t):
        ls = t.splitlines(True)
        moved = [l for l in ls if first in l]
        rest = [l for l in ls if first not in l]
        at = max((k for k, l in enumerate(rest) if then in l), default=None)
        return t if at is None or not moved else "".join(rest[:at + 1] + moved + rest[at + 1:])
    return f

# rule: (file index 0 spec, 1 plan, 2 tasks; edit)
PLANTS = {
 "D-III-contract": [(1, rep(", `aurora_contracts.gate`", "")), (1, rep(", `aurora_contracts.front`", ""))],
 "D-III-task": [(2, rep("Test that fails when an unauthenticated", "Never write a Test that fails when an unauthenticated")), (2, drop("unauthenticated call")), (2, rep("is not refused", "is refused"))],
 "D-I-voice": [(2, rep("Contract test that each screen", "No Contract test that each screen")), (2, rep(" by text and by voice", "")), (2, rep("by text and by voice", "by text, not by voice"))],
 "D-II-adapted": [(1, rep("no adopted part is named for this feature.", "adopted parts are pinned and adapted from outside."))],
 "D-II-reuse": [(2, rep("Judge the cached", "Do not Judge the cached")), (2, drop("Judge the cached")), (2, after("Judge the cached", "Implement ")), (1, drop("bench/reuse/"))],
 "D-V-leaves": [(1, rep("classified data never leaves the server", "classified data may leave the server")),
                (1, rep("Only unclassified data goes to them", "No data leaves the server and no data leaves the server"))],
 "D-VI-setup": [(2, drop("GPL archives from their publisher")), (2, drop("Pin Redis")),
                (2, rep("Make the installation package download", "Do not let the installation package download")),
                (2, rep("[US1] Pin Redis", "[US1] Do not pin Redis"))],
 "E-gap-test": [(2, rep("Test that fails while this gap", "Skip the Test that fails while this gap")), (2, drop("while this gap is open")), (2, after("while this gap is open", "Close the gap."))],
 "E-interface": [(2, rep("Test that fails when the interface", "Skip the Test that fails when the interface")), (2, drop("interface named in plan.md")), (2, rep("does not answer", "answers"))],
 "F-store": [(1, rep("AURORA's own records on the company's server", "The store of the adopted part"))],
 "F-device": [(1, rep(", plus the member's own device", "")), (1, rep("plus the member's own device", "never the member's own device"))],
 "A-repeat": [(0, lambda t: re.sub(r"(System MUST provide )([^\n]+)\.\n", r"\1\2: \2.\n", t, count=1))],
}

def main(specs, matrix=ROOT / "spec/matrix.md"):
    m, tot, hit, out = A.rows(matrix), 0, 0, []
    feats = json.loads((ROOT / "spec/features.json").read_text())
    for rule, plants in PLANTS.items():
        for n, (which, edit) in enumerate(plants, 1):
            made, missed = 0, []
            for f in feats:
                i = f["id"]
                docs = [(specs / i / x).read_text() for x in ("spec.md", "plan.md", "tasks.md")]
                new = list(docs); new[which] = edit(docs[which])
                if new[which] == docs[which] or rule in A.analyze(i, f["feature"], *m[i], *docs):
                    continue
                made += 1
                if rule not in A.analyze(i, f["feature"], *m[i], *new):
                    missed.append(i)
            tot += made; hit += made - len(missed)
            out.append("%-16s plant %d: caught %d of %d%s" % (rule, n, made - len(missed), made, "; missed: " + " ".join(missed[:6]) if missed else ""))
    out.append("total caught %d of %d" % (hit, tot))
    return hit, tot, "\n".join(out)

if __name__ == "__main__":
    hit, tot, text = main(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "specs")
    print(text)
    sys.exit(0 if hit == tot and tot else 1)
