#!/bin/sh
# 3-way merge of the round 27 entries into E0142, base = E0136. Usage: sh merge.sh <bench dir> <out dir>
set -e
B=$1/r026/w25b9/master; M=$2
[ -e "$M" ] || cp -r $1/r027/w8b74/master "$M"
for d in $DIRS; do
  (cd $1/$d && find . -type f ! -path '*__pycache__*' ! -path '*.pytest*' ! -path './specs/*/design.md') | while read f; do
    s=$1/$d/$f
    if [ ! -e $B/$f ]; then if [ -e $M/$f ]; then cmp -s $s $M/$f || echo "NEWCLASH $d $f"; else mkdir -p $(dirname $M/$f); cp $s $M/$f; echo "add $d $f"; fi
    elif ! cmp -s $s $B/$f; then
      if git merge-file -L ours -L base -L theirs $M/$f $B/$f $s >/dev/null 2>&1; then echo "merged $d $f"; else echo "CONFLICT $d $f $(grep -c '^<<<<<<<' $M/$f)"; fi
    fi
  done
done
