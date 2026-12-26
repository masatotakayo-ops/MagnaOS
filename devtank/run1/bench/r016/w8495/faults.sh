#!/bin/sh
# Each planted fault must turn the smoke run red. Called by run.sh on a running fixture.
P=$1; F=$2; export SMOKE_WAIT=60
dc() { docker compose -p $P -f $F "$@"; }
T=$(mktemp -d); mkdir "$T/d"; cp deploy/smoke.sh deploy/smoke.py "$T/d/"
caught=0; total=0
try() { total=$((total+1)); out=$(sh "${SM:-deploy/smoke.sh}" $P 2>&1); rc=$?
  # caught only if the run is red AND the line that names this fault is there
  if [ $rc != 0 ] && echo "$out" | grep -q "^FAIL  $2"; then caught=$((caught+1)); r=CAUGHT; else r=SURVIVED; fi
  echo "== fault: $1 -> $r (exit $rc)"; echo "$out" | grep -E '^(FAIL|smoke:)' | cut -c1-150; }
dc stop livekit >/dev/null 2>&1; try "livekit stopped" "service livekit"; dc start livekit >/dev/null 2>&1; dc up -d --wait >/dev/null 2>&1
c=$(dc ps -q redis)
printf 'services:\n  redis:\n    healthcheck: {disable: true}\n' > "$T/nohc.yaml"
dc -f "$T/nohc.yaml" up -d --wait redis >/dev/null 2>&1; try "redis has no health check" "service redis: running 0 no-healthcheck"; dc up -d --wait >/dev/null 2>&1
printf 'services:\n  aurora:\n    environment: {AURORA_MODEL_URL: "http://nowhere:11434"}\n' > "$T/url.yaml"
dc -f "$T/url.yaml" up -d --wait aurora >/dev/null 2>&1; try "model setting points nowhere" "model answers"
printf 'services:\n  aurora:\n    environment: {AURORA_BUZZ: ""}\n' > "$T/buzz.yaml"
dc -f "$T/buzz.yaml" up -d --wait aurora >/dev/null 2>&1; try "Buzz missing and not declared a stand-in" "required service buzz"; dc up -d --wait >/dev/null 2>&1
# probe faults: change a copy of the probe or the image's code, never the originals
SM=$T/d/smoke.sh
sed 's/E.get("KC_PASS", ""))$/E.get("KC_PASS", "") + "x")/' deploy/smoke.py > "$T/d/smoke.py"; try "keycloak password wrong" "keycloak issues"
sed 's/^def livekit_room():/os._exit(0)\ndef livekit_room():/' deploy/smoke.py > "$T/d/smoke.py"; try "probe dies part way with exit 0" "behaviour probe did not finish"
cp deploy/smoke.py "$T/d/smoke.py"; unset SM
a=$(dc ps -q aurora)
docker exec $a sed -i 's/if not problems else problems/if not problems else problems/;s/perm.check(p, "read", desktop, data_class="internal")/raise perm.Refused("broken")/' aurora_slice/server.py
try "slice code in the image broken (every signed-in read refused)" "aurora story"
dc up -d --force-recreate --wait aurora >/dev/null 2>&1
echo "planted faults caught: $caught of $total"
echo "== control: repaired stack"; sh deploy/smoke.sh $P | tail -1
rm -rf "$T"
