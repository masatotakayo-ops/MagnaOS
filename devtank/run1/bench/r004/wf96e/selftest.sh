# Plants 3 defects in map.py (wrong path, wrong field, wrong source regex); check.py must fail each time.
cd "$(dirname "$0")"; T=$(mktemp -d); n=0
for s in 's#users/{user-id}\x27#users/{uid}\x27#' 's#UserRepresentation.firstName#UserRepresentation.firstNme#' 's#pub struct BackupConfig#pub struct BackupCfg#'; do
  cp check.py map.py mockup_dump.json keycloak-openapi.json "$T"; sed -i "$s" "$T/map.py"; cmp -s map.py "$T/map.py" && continue
  python3 -B "$T/check.py" >/dev/null 2>&1 || n=$((n+1)); done; rm -rf "$T"; echo "SELFTEST caught $n of 3"
