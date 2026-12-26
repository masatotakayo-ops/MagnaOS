# Control: the same checks on the unchanged E0074 master (base/). Run from this folder: sh control.sh
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1; T=$(mktemp -d); cp -r base "$T/b"
sed 's/else "reject ") + i/else "deny ") + i/' master/crash.py > "$T/b/crash.py"
echo "== E0074: kill sweep with a rejected worker request"; (cd "$T/b" && timeout 200 python3 crash.py --story reject --single --stand-in-signature)
cat > "$T/b/c.py" <<'P'
from aurora_slice import core
from aurora_slice.__main__ import person
s = core.Slice(core.load_story()); me = person(s.story); s.story["facts"] = []
for w in (s.story["request"], "approve the start", "approve the send"): s.say(w, me)
print("E0074, empty facts list:", s.jobs["J1"].state, "messages", len(s.buzz_mock.log))
s = core.Slice(core.load_story("aurora_slice/config/injection.json")); me = person(s.story)
for w in (s.story["request"], "approve the start", "approve the request"): s.say(w, me)
print("E0074, default setting, asker approves the poisoned request: sent outside", len(s.noca_mock.outbound))
P
(cd "$T/b" && python3 c.py); echo "E0074 Reject buttons in bridge.js: $(grep -c data-slice-no "$T/b/aurora_slice/bridge.js")"
rm -rf "$T"
