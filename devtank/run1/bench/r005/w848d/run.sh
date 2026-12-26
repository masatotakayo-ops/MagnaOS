#!/bin/sh
# Run the published AgentVerse OS v0.2.0 release binary in a private network+mount namespace, as nobody, and call it.
# Needs root (for unshare). Re-downloads 11.8 MB if REL (dir holding the tar.gz) is not given. About 20 s.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
URL=https://github.com/agentverse-os/AgentVerse-OS/releases/download/v0.2.0/agentverse-os-0.2.0-x86_64.tar.gz
SHA=6df13391c9aaf2534db27abbb96512b22dd9374d4a6159e7bad72ceebba971f1
W=${REL:-}
if [ -z "$W" ]; then W=$(mktemp -d "${TMPDIR:-$HERE}/rel.XXXXXX"); trap 'rm -rf "$W"' EXIT; fi
[ -f "$W/agentverse-os-0.2.0-x86_64.tar.gz" ] || curl -sSL --max-time 200 -o "$W/agentverse-os-0.2.0-x86_64.tar.gz" $URL
echo "$SHA  $W/agentverse-os-0.2.0-x86_64.tar.gz" | sha256sum -c - >/dev/null
rm -rf "$W/x"; mkdir "$W/x"; tar xzf "$W/agentverse-os-0.2.0-x86_64.tar.gz" -C "$W/x"
SRC=${SRC:-/tmp/claude-0/s/810509977660/bench/AgentVerse-OS}
unshare -n -m -p -f --mount-proc sh "$HERE/inner.sh" "$HERE" "$W/x" "$SRC"
