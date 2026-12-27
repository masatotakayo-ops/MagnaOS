"""python3 -m aurora_slice.verify DIR [--pub HEX] [--witness DIR]   exit 0 only if the chain, the state, the files,
and (when given) the outside witness agree."""
import os, sys
from .ledger import STATE, check_folder
from .witness import Witness
from aurora_contracts import events

def main(argv):
    pub = argv[argv.index("--pub") + 1] if "--pub" in argv else None
    problems, entries = check_folder(argv[0], pub=pub, state=os.path.exists(os.path.join(argv[0], "state.json")))
    if "--witness" in argv:
        try:
            problems += Witness(argv[argv.index("--witness") + 1]).problems([events.Ledger._hash(e) for e in entries])
        except (OSError, ValueError, KeyError) as err:
            problems.append("witness unreadable: %s" % err)
    n = sum(e["type"] == STATE for e in entries)
    print("%d entries (%d events, %d state records): %s" % (len(entries), len(entries) - n, n,
          "VERIFIED" if not problems else "FAILED: " + "; ".join(problems)))
    return 1 if problems else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
