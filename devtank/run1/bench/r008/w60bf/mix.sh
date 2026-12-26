#!/bin/sh
# sh mix.sh : this identity.py together with E0042's front, adapter, and socket tests.
W=$(cd "$(dirname "$0")" && pwd); O=$W/../../r007/w5753/master; T=$(mktemp -d); cp -r "$W/master/." "$T"
cp $O/aurora_contracts/front.py $T/aurora_contracts/; cp $O/aurora_contracts/adapters/agentverse.py $T/aurora_contracts/adapters/
cp $O/tests/test_front_http.py $T/tests/; cp $O/tests/cloudd_routes.json $T/tests/front_routes.json
python3 - "$T" <<'PY'
import sys
T=sys.argv[1]
p=T+'/aurora_contracts/front.py'; s=open(p).read()
a=s.index('_SHA256 = bytes'); b=s.index('def front_call')
open(p,'w').write(s[:a]+'from .identity import _SHA256, authenticate as verify_token\n\n'+s[b:])
p=T+'/tests/test_front_http.py'; s=open(p).read().replace('"sub": role.lower(),','"sub": role.lower(), "typ": "Bearer",').replace('"cloudd_routes.json"','"front_routes.json"'); open(p,'w').write(s)
PY
cd "$T" && python3 -B -m pytest -q -p no:cacheprovider tests/test_front_http.py tests/test_identity.py 2>&1 | tail -4; rm -rf "$T"
