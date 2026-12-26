cd "$(dirname "$0")" && sha256sum -c keycloak-openapi.sha256 && node extract.js && python3 -B check.py
python3 -B patch.py && cp split.tsv admin.tsv keycloak-openapi.json master/ev/ && python3 -B master/ev/matrixlint.py ../../spec/features.json master/MASTER.md
python3 -B /home/user/MagnaOS/devtank/skill/skills/devtank-cell-swarm/scripts/gapfind.py matrix ../../spec/features.json master/MASTER.md
sh selftest.sh
