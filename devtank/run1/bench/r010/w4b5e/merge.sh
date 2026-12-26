#!/bin/sh
# usage: sh merge.sh SRC_MASTER   : three-way merge of SRC (base E0047 = r008/w7e85) into ./master
cd "$(dirname "$0")"; B=../../r008/w7e85/master; S=$1
(cd $S && find . -type f -not -path '*__pycache__*' -not -path './specs/*' -not -name '*.pyc') | while read f; do
  if [ -f "$B/$f" ]; then
    cmp -s "$B/$f" "$S/$f" && continue
    cmp -s "master/$f" "$B/$f" && { cp "$S/$f" "master/$f"; echo "take  $f"; continue; }
    cmp -s "master/$f" "$S/$f" && continue
    if [ "$f" = ./breaks.py ]; then python3 -B breaks_merge.py "$B/$f" "$S/$f" "master/$f"; else git merge-file -q "master/$f" "$B/$f" "$S/$f"; n=$?; echo "merge $f conflicts=$n"; fi
  else
    if [ -f "master/$f" ]; then cmp -s "master/$f" "$S/$f" || echo "BOTHNEW $f"; else mkdir -p "master/$(dirname $f)"; cp "$S/$f" "master/$f"; echo "new   $f"; fi
  fi
done
