#!/bin/sh
# sh run.sh  : up, calls run twice, browser run, two planted faults, down -v. About 4 minutes.
W=$(cd "$(dirname "$0")" && pwd); M=$W/master; P=r18c004
dc() { docker compose -p $P -f $M/deploy/compose.yaml --env-file $M/deploy/.env "$@"; }
T=$(mktemp -d); cp $M/aurora_contracts/job.py $T/job.py; cp $M/aurora_slice/bridge.js $T/bridge.js
trap 'cp $T/job.py $M/aurora_contracts/job.py; cp $T/bridge.js $M/aurora_slice/bridge.js; dc down -v >/dev/null 2>&1; rm -rf $T $M/deploy/.env; echo "down -v done"' EXIT
sh $M/deploy/up.sh $P || exit 1
PW=$(sed -n 's/^STAGING_PASSWORD=//p' $M/deploy/.env)
inside() { dc exec -T -e PW="$PW" -e PYTHONDONTWRITEBYTECODE=1 slice python "$@"; }
view() {
  inside deploy/staging/warn_check.py prep
  inside -c 'import sys; sys.path[:0]=["/app","/app/deploy/staging"]; sys.argv=["x","none"]; exec(open("/app/deploy/staging/warn_check.py").read().split("mode = sys.argv")[0]); print(token("lena"))' > $T/tok
  IP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$(dc ps -q slice)")
  REQ=$(inside -c 'import sys; sys.path.insert(0,"/app"); from aurora_slice import core; print(core.load_story()["request"])' | tr -d '\r')
  timeout 120 node $W/warn_view.js "$IP" $T/tok "$REQ" $W/$1.png
  inside deploy/staging/warn_check.py after
}
again() { dc restart slice >/dev/null 2>&1; dc up -d --wait --wait-timeout 90 slice >/dev/null 2>&1; }
echo "== A: calls, run 1";  inside deploy/staging/warn_check.py; echo "exit $?"
echo "== B: calls, run 2 on the same stack"; inside deploy/staging/warn_check.py; echo "exit $?"
echo "== C: browser"; view warn_decide
echo "== D: planted, warning only above 80 percent"
sed -i 's/if used >= self.warn_at - 1e-9 and not warned:/if used > self.warn_at + 1e-9 and not warned:/' $M/aurora_contracts/job.py
grep -c 'used > self.warn_at' $M/aurora_contracts/job.py; again; inside deploy/staging/warn_check.py; echo "exit $?"
cp $T/job.py $M/aurora_contracts/job.py; again
echo "== E: planted, interface drops the warning"
sed -i "s/if(e.type==='budget.warn')/if(e.type==='budget.gone')/" $M/aurora_slice/bridge.js
grep -c 'budget.gone' $M/aurora_slice/bridge.js; view planted_no_card
cp $T/bridge.js $M/aurora_slice/bridge.js
echo "== F: repaired again"; inside deploy/staging/warn_check.py; echo "exit $?"
