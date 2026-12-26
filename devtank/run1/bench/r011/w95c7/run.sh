#!/bin/sh
# One command: sh run.sh   (about 10 s, one core)
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1
O=$(mktemp -d)
echo "== state changes with no Ledger entry =="; python3 ledgerwatch.py "$O"
echo; echo "== E0056 check() as called by default =="; python3 ledger_tamper.py "$O/story.jsonl" "$O/story.head" "python3 verify_current.py {ledger} {head}"
echo; echo "== E0056 check(head) =="; python3 ledger_tamper.py "$O/story.jsonl" "$O/story.head" "python3 verify_current.py {ledger} {head} --head"
# reference verifier: same entries re-signed with a key held outside the code
python3 - "$O" <<'PY'
import json, secrets, sys
from aurora_contracts import events
o = sys.argv[1]; k = secrets.token_hex(32).encode()
led = events.Ledger(*events.hmac_keys(k))
for l in open(o + "/story.jsonl"):
    e = json.loads(l); led.emit(e["type"], e["actor"], e["desktop"], job=e["job"], data=e["data"], ts=e["ts"])
open(o + "/key", "wb").write(k)
open(o + "/ref.jsonl", "w").write("".join(json.dumps(e) + "\n" for e in led.events))
open(o + "/ref.head", "w").write(led.head())
PY
REF="python3 ledger_verify.py {ledger} {head} $O/key"
echo; echo "== reference verify command =="; python3 ledger_tamper.py "$O/ref.jsonl" "$O/ref.head" "$REF"
for g in head fields dupkey; do echo; echo "== reference with guard $g off =="; GUARD_OFF=$g python3 ledger_tamper.py "$O/ref.jsonl" "$O/ref.head" "$REF" | grep -E 'ACCEPTED|of'; done
echo; echo "== built-in test secret (guard key off) =="; GUARD_OFF=key python3 ledger_tamper.py "$O/story.jsonl" "$O/story.head" "python3 ledger_verify.py {ledger} {head} x" | grep -E 'ACCEPTED|of'
rm -rf "$O"
