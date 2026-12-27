#!/bin/sh
# one break per guard on a throwaway copy, then the unbroken tree green
W=$(cd "$(dirname "$0")" && pwd)
for B in no_write own_copy wizard_wins; do
  T=$(mktemp -d); cp -r "$W/master" "$T/m"; cd "$T/m"
  python3 -B - $B <<'P'
import sys
def sub(f,a,b):
    s=open(f).read(); assert s.count(a)==1,(f,a); open(f,'w').write(s.replace(a,b))
F='aurora_slice/first_run.py'; W='self.top.settings.set("sys.model", owner, plan["model"], src="settings")'
if sys.argv[1]=='no_write': sub(F,W,'pass')
if sys.argv[1]=='own_copy': sub(F,'owner=made[0],','owner=made[0], model=plan["model"],')
if sys.argv[1]=='wizard_wins': sub('aurora_slice/settings_api.py','    lock = holder.locks.get(key)\n','    if key == MODEL and holder.ledger.events:\n        for e in holder.ledger.events:\n            if e["type"] == "setting.changed" and e["data"]["key"] == MODEL: return "m1"\n    lock = holder.locks.get(key)\n')
P
  timeout 100 python3 -B -m pytest -q -p no:cacheprovider tests/test_one_model.py 2>&1 | tail -1 | sed "s/^/$B: /"; cd /; rm -rf "$T"
done
cd "$W/master" && timeout 100 python3 -B -m pytest -q -p no:cacheprovider tests/test_one_model.py tests/test_setup.py tests/test_settings*.py 2>&1 | tail -1 | sed 's/^/unbroken: /'
