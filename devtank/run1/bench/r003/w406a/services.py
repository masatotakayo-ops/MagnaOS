# Adds the AURORA service, its interface and anchors to six rows of the round 2 MASTER. Status unchanged.
import csv, pathlib, sys
here = pathlib.Path(__file__).parent
master = here / "../../r002/wf2fd/MASTER.md"
S = {
 "people": ("AURORA Directory service", "POST /events (NIP-98): kind 9030 adds the person's key, kind 0 profile, kind 41010 opens a DM",
   "Closes: a key per company sign-in, custody, and the screen. Sender of 9030 must be relay admin or owner."),
 "groups": ("AURORA Groups adapter", "POST /events: kind 9007 creates a Buzz channel (never type group), kind 9000 adds a person or bot",
   "Closes: map AURORA Groups to channels and the screen. Type group refuses agents."),
 "channels": ("AURORA Notification router", "POST /agents/api/notify/channels (kind webhook, signed) plus POST /agents/api/notify/bindings (scope all)",
   "Closes: per person delivery, since an AgentVerse channel carries no workspace user (owner_id is a Telegram id). Receiver checks X-AgentVerse-Signature."),
 "devices": ("AURORA Device registry", "POST /agents/api/push/subscribe (one owner only); GET /api/ca.crt",
   "Closes: device list per person. AgentVerse keeps at most 20 subscriptions for everyone, so a company needs AURORA's own web push."),
 "network": ("AURORA Network service", "host CLI tailscale login --login-server URL (Tailscale documentation, not in any clone), then POST /api/setup/tailscale/login",
   "Closes: the Headscale address, which AgentVerse never passes. Do not call switch-host on Headscale: it needs HTTPS certificates, so keep the internal CA (inference)."),
 "widgets": ("AURORA desktop client + settings service", "PUT /api/settings/desktop (key widgets) for the nine built-in types only",
   "Run here: an AURORA widget type written to settings makes the header expression throw TypeError. AURORA widgets need AURORA's own client."),
}
anc = {}
for l in (here / "anchors.tsv").read_text().splitlines():
    i, f, n, _ = l.split("\t"); anc.setdefault(i, []).append(f"{f}:{n}")
out, rows = [], []
for line in master.read_text().splitlines():
    c = [x.strip() for x in line.split("|")]
    if len(c) > 7 and c[1] in S:
        svc, itf, note = S[c[1]]
        c[3] += " + " + svc
        c[4] += "; " + itf
        have = [x.strip() for x in c[5].split(";")]
        c[5] = "; ".join(have + [a for a in anc[c[1]] if a not in have])
        if c[1] == "widgets": c[5] += "; bench/r003/w406a/widget_probe.out"
        c[6] += " AURORA: " + note
        line = "| " + " | ".join(c[1:-1]) + " |"
        rows.append(line)
    out.append(line)
(here / "matrix.md").write_text("\n".join(out) + "\n")
print(len(rows), "rows changed")
