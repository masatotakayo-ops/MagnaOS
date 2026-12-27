"""L2 tamper suite for any Ledger verify command.

  python3 ledger_tamper.py LEDGER.jsonl HEADFILE "CMD with {ledger} {head}"

LEDGER.jsonl: one signed entry per line. HEADFILE: the head hash, kept outside the ledger.
CMD must exit 0 on a sound ledger and non-zero on a broken one. Every case below must be refused. The last case hands CMD a forged head file, so CMD must use {head}
and is only safe against it when its signing key is not one the attacker knows.
"""
import hashlib, json, os, subprocess, sys, tempfile

def body(e):
    return json.dumps({k: e[k] for k in ("seq","type","ts","actor","desktop","job","data","prev")}, sort_keys=True).encode()

def cases(lines):
    es = [json.loads(l) for l in lines]
    m = len(es) // 2
    dump = lambda x: [json.dumps(e) for e in x]
    def edit(name, fn):
        c = [json.loads(l) for l in lines]; fn(c[m]); return name, dump(c)
    yield edit("data value changed", lambda e: e["data"].update(id=str(e["data"].get("id")) + "x"))
    yield edit("actor changed", lambda e: e.update(actor="mallory"))
    yield edit("desktop changed", lambda e: e.update(desktop="finance"))
    yield edit("time changed", lambda e: e.update(ts=e["ts"] + 1))
    yield edit("signature changed", lambda e: e.update(sig=("0" if e["sig"][0] != "0" else "1") + e["sig"][1:]))
    yield edit("unsigned field added", lambda e: e.update(approved_by="owner"))
    yield "middle entry removed", lines[:m] + lines[m+1:]
    yield "two entries swapped", lines[:m] + [lines[m+1], lines[m]] + lines[m+2:]
    yield "last entry repeated", lines + [lines[-1]]
    yield "tail cut off", lines[:-1]
    yield "ledger emptied", []
    shadow = '{"actor": "mallory", ' + lines[m][1:]        # JSON keeps the last key; a text reader sees the first
    yield "shadow key in the text", lines[:m] + [shadow] + lines[m+1:]
    # an attacker who knows the test secret built into hmac_keys rewrites one actor and re-signs the chain
    import hmac
    c = [json.loads(l) for l in lines]; c[m]["actor"] = "mallory"; prev = ""
    for e in c:
        e["prev"] = prev
        e["sig"] = hmac.new(b"test" + e["actor"].encode(), body(e), hashlib.sha256).hexdigest()
        prev = hashlib.sha256(body(e) + e["sig"].encode()).hexdigest()
    yield "re-signed with the built-in test secret", dump(c)
    yield "same, and the head file rewritten", dump(c), prev

def run(cmd, ledger, head):
    return subprocess.run(cmd.format(ledger=ledger, head=head), shell=True, capture_output=True, timeout=60).returncode

def main(ledger, head, cmd):
    lines = [l for l in open(ledger).read().splitlines() if l]
    if len(lines) < 3 or run(cmd, ledger, head) != 0:
        print("UNUSABLE: need 3 or more entries and a command that accepts the sound ledger"); return 2
    missed = total = 0
    with tempfile.TemporaryDirectory() as d:
        for name, broken, *forged in cases(lines):
            h = head
            if forged:
                h = os.path.join(d, "head"); open(h, "w").write(forged[0])
            p = os.path.join(d, "l.jsonl")
            open(p, "w").write("".join(l + "\n" for l in broken))
            ok = run(cmd, p, h) != 0
            total += 1; missed += not ok
            print(("refused " if ok else "ACCEPTED") + "  " + name)
    print("%d of %d tampered ledgers accepted" % (missed, total))
    return 1 if missed else 0

if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
