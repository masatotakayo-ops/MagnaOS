#!/bin/sh
# One break per guard, one call per step (each under 5 min on a loaded machine), one stack:
#   sh plants.sh up | sig | dedupe | anyevent | ontoken | nohook | restored | down
# A break restarts only what changed, starts from an empty Ledger, prints the red lines, and restores the file.
cd "$(dirname "$0")/master" || exit 1
P=r19c005
C="docker compose -p $P -f deploy/compose.yaml --env-file deploy/.env"
export PYTHONDONTWRITEBYTECODE=1
KEEP=$(mktemp -d); cp aurora_slice/meeting.py deploy/staging/slice_service.py deploy/compose.yaml "$KEEP"
restore() { cp "$KEEP/meeting.py" aurora_slice/; cp "$KEEP/slice_service.py" deploy/staging/; cp "$KEEP/compose.yaml" deploy/; }
trap 'restore; rm -rf "$KEEP"' EXIT
trap 'exit 1' INT TERM
fresh() { $C exec -T slice sh -c 'rm -rf /data/plant /data/finance'; $C restart slice >/dev/null 2>&1; $C up -d --wait slice >/dev/null 2>&1; }
edit() { python3 -c 'import sys;f,a,b=sys.argv[1:];s=open(f).read();assert s.count(a)==1,(f,a);open(f,"w").write(s.replace(a,b))' "$@" || exit 1; }
red() { fresh; python3 deploy/join_live.py $P 2>&1 | grep -E '^FAIL|^join_live|Error' | cut -c1-200
        echo "-- meeting.join rooms in the plant Ledger:"; $C exec -T slice sh -c 'grep "\"type\": \"meeting.join\"" /data/plant/ledger.jsonl | grep -o "\"id\": \"[^\"]*\""' | sort | uniq -c; }
echo "===== $1"
case $1 in
 up) rm -f deploy/.env; sh deploy/up.sh $P >/dev/null 2>&1 && echo "stack healthy";;
 sig) edit aurora_slice/meeting.py 'if not hmac.compare_digest(good, _unb64(sig)):' 'if False:'; red;;
 dedupe) edit aurora_slice/meeting.py '        return False
    ledger.emit' '        pass
    ledger.emit'; red;;
 anyevent) edit aurora_slice/meeting.py 'if ev.get("event") != "participant_joined":' 'if not ev.get("participant"):'; red;;
 ontoken) edit deploy/staging/slice_service.py 'desktop, a["room"])}' 'desktop, a["room"])}
                    meeting.joined(app.ledger, desktop, app.agent_for(p).id, a["room"], time.time())'; red;;
 nohook) sed -i '/LIVEKIT_CONFIG:/d' deploy/compose.yaml; $C up -d --wait livekit >/dev/null 2>&1; red
         restore; $C up -d --wait livekit >/dev/null 2>&1;;
 restored) red;;
 down) $C down -v >/dev/null 2>&1; rm -f deploy/.env; echo "left: $(docker ps -aq --filter label=com.docker.compose.project=$P | wc -l) containers";;
esac
