# sh control.sh : the same kill sweep on the previous master E0079 (which says "deny" where this one also takes "reject")
H=$(cd "$(dirname "$0")" && pwd); export PYTHONDONTWRITEBYTECODE=1; T=$(mktemp -d)
cp -r "$H/../../r014/w7404/master" "$T/c"; sed 's/"reject "/"deny "/; s/self\.acts = WORKER$/self.code = WORKER/' "$H/master/crash.py" > "$T/c/crash.py"
cd "$T/c" || exit 1
for s in clean reject approve jail; do echo "== E0079 $s"; python3 crash.py --story $s --single --stand-in-signature | grep -E "unbroken run:|single kill"; done
rm -rf "$T"
