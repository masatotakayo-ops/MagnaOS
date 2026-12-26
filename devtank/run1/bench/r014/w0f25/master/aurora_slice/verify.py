"""python3 -m aurora_slice.verify DIR [--pub HEX]   exit 0 only if the chain, the state, and the files agree."""
import os, sys
from .ledger import STATE, check_folder

def main(argv):
    pub = argv[argv.index("--pub") + 1] if "--pub" in argv else None
    problems, entries = check_folder(argv[0], pub=pub, state=os.path.exists(os.path.join(argv[0], "state.json")))
    n = sum(e["type"] == STATE for e in entries)
    print("%d entries (%d events, %d state records): %s" % (len(entries), len(entries) - n, n,
          "VERIFIED" if not problems else "FAILED: " + "; ".join(problems)))
    return 1 if problems else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
