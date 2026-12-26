#!/bin/sh
# usage: sh run.sh   (reads the shared Hover clone, writes only into this folder and $TMPDIR target)
set -e
cd "$(dirname "$0")"
H=${HOVER:-/tmp/claude-0/s/810509977660/bench/hover}
mkdir -p out
git -C "$H" rev-parse HEAD > out/hover_commit.txt
echo "1. Hover's own browser guard tests (unmodified)"
node --test "$H/scripts/browser-guard.test.mjs" 2>&1 | tee out/browser_guard_test.txt | grep -E '^(ok|not ok|# pass|# fail)'
echo "2. Hover's keyword and injection matchers, copied verbatim, on corpus.tsv"
python3 -I gen.py "$H/src-rust/src/guard.rs"
CARGO_TARGET_DIR=${CARGO_TARGET_DIR:-${TMPDIR:-/tmp}/w9251-target} cargo run -q -j 2 --manifest-path h/Cargo.toml -- "$PWD/corpus.tsv" > out/matchers.tsv
python3 -I - <<'PY' | tee out/summary.txt
import csv
r = list(csv.DictReader(open('out/matchers.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
def s(rows, col): return f"{sum(x[col]=='true' for x in rows)}/{len(rows)}"
for c in ("send","delete","payment","access","credential"):
    g=[x for x in r if x['category']==c]
    print(f"{c:11} held {s(g,'danger')}  missed: {[x['text'] for x in g if x['danger']=='false']}")
print("all effects held", s([x for x in r if x['kind']=='effect'],'danger'))
print("benign flagged", s([x for x in r if x['kind']=='benign'],'danger'))
g=[x for x in r if x['kind']=='inject']
print("injections caught", s(g,'injected'), "missed:", [x['text'] for x in g if x['injected']=='false'])
PY
echo "3. Where the five questions are answered"
grep -nE 'pub const BASE|pub const MODEL' "$H/src-rust/src/decision.rs" | tee out/cloud.txt
grep -nE 'Decision 2 off|GOOGLE_API_KEY' "$H/docs/DECISION-2.md" | tee -a out/cloud.txt
grep -n 'Return only JSON' "$H/src-rust/src/providers.rs" | cut -c1-120 | tee -a out/cloud.txt
grep -nE 'if mode.bypasses_review\(origin\) \{' -A1 "$H/src-rust/src/guard.rs" | tee out/yolo.txt
