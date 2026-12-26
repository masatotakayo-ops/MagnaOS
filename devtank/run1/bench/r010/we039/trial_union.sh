#!/bin/sh
# Trial 3-way merge on base E0047. Usage: sh trial_merge.sh <noca-dir: w0bd5|wf539> <outdir>
B=/home/user/MagnaOS/devtank/run1/bench; N=$1; O=$2
rm -rf "$O"; mkdir -p "$O"; cd "$O" || exit 1
put() { find . -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +; cp -a "$1"/. .; find . -name __pycache__ -o -name .pytest_cache | xargs rm -rf; git add -A -f; git commit -qm "$2" --allow-empty; }
git init -q; echo "breaks.py merge=union
tests/*.py merge=union" > .git/info/attributes; git config user.email t@t; git config user.name t; git config commit.gpgsign false
put $B/r008/w7e85/master base; git branch base
for x in r009/w91da:E0053 r009/$N:noca r009/w187c:E0049 r009/w35ac:E0054; do
  git checkout -q -B ${x#*:} base; put $B/${x%:*}/master ${x#*:}; done
git checkout -q -B merged E0053
for n in noca E0049 E0054; do
  if git merge -q --no-edit $n >/dev/null 2>&1; then echo "$n: clean"; else
    echo "$n: conflicts"; for f in $(git diff --name-only --diff-filter=U); do echo "   $f hunks=$(grep -c '^<<<<<<<' $f)"; done
    git add -A; git commit -qm "merge $n with markers"; fi
done
