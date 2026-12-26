#!/bin/sh
# sh run.sh smoke|breaks  : start the stack on a scratch copy of master/, check, tear down.
set -u
H=$(cd "$(dirname "$0")" && pwd); P=r18c005; T=$(mktemp -d); cp -r "$H/master/." "$T/"
C() { docker compose -p $P -f "$T/deploy/compose.yaml" --env-file "$T/deploy/.env" "$@"; }
trap 'C down -v >/dev/null 2>&1; rm -rf "$T"' EXIT INT TERM
sh "$T/deploy/up.sh" $P >/dev/null 2>&1 || { echo "stack did not start"; C ps; exit 1; }
PW=$(sed -n 's/^STAGING_PASSWORD=//p' "$T/deploy/.env")
roles() { C exec -T -e PW="$PW" -e PYTHONDONTWRITEBYTECODE=1 slice python deploy/staging/role_check.py; }
if [ "$1" = roles ]; then
  roles; echo "--- second run on the same ledger"; roles
elif [ "$1" = smoke ]; then
  sh "$T/deploy/smoke.sh" $P
else
  plant() { # name file old new
    cp "$T/$2" "$T/orig"
    python3 -I -c 'import sys;p,a,b=sys.argv[1:];t=open(p).read();assert t.count(a)==1,a;open(p,"w").write(t.replace(a,b))' "$T/$2" "$3" "$4" || exit 1
    C restart slice >/dev/null 2>&1; C up -d --wait slice >/dev/null 2>&1 || { echo "$1: slice not healthy"; C logs slice | tail; }
    echo "--- plant $1"; roles; cp "$T/orig" "$T/$2"
  }
  plant P1-gate-approves-anyone aurora_contracts/gate.py 'if not perm.may_approve(approver, item["owner"], item["effect"], item["desktop"]):' 'if False:'
  plant P2-deny-unchecked aurora_slice/core.py 'if not perm.may_approve(approver, d["owner"], d["effect"], d["desktop"]):
            raise perm.Refused("this person may not decide it")
        if d["kind"] == "worker":
            if self.answer_mode()' 'if False:
            pass
        if d["kind"] == "worker":
            if self.answer_mode()'
  plant P3-any-member-approves aurora_contracts/permissions.py 'and approver.id == requester_id' 'and True'
  C restart slice >/dev/null 2>&1; C up -d --wait slice >/dev/null 2>&1; echo "--- restored"; roles
fi
