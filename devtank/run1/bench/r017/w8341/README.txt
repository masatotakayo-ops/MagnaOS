Commands (from w8341/):
  python3 plants.py                      local, about 60 s: one planted break per clause -> plants.txt
  cd master && export AURORA_STORY=aurora_slice/config/injection.json && sh deploy/up.sh P && sh deploy/restart.sh P
      then: docker compose -p P -f deploy/compose.yaml --env-file deploy/.env down -v; rm deploy/.env   (about 4 min) -> stack_injection.txt
baseline_unchanged_compose.txt: same checks on the E0092 compose.yaml and slice_service.py (R6 fails).
up_check_default.txt: E0092 up_check on the changed compose. suite.txt: 4 old test files.
