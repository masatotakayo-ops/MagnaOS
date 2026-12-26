#!/bin/sh
# Compile AgentVerse's gate route renderer VERBATIM (gate.rs, "pub enum Upstream" up to routes_for) with rustc, no crates.
set -eu
W=$(cd "$(dirname "$0")" && pwd); F=/tmp/claude-0/s/810509977660/bench/AgentVerse-OS/cloudd/src/gate.rs
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
awk '/^pub enum Upstream/{p=1} /^\/\/\/ Routes from grants/{p=0} p' "$F" > "$T/s.rs"
cat >> "$T/s.rs" <<'R'
fn main() {
    let routes = [
        GateRoute { capability: "db", upstream: Upstream::Internal("postgres:5432".into()) },
        GateRoute { capability: "llm", upstream: Upstream::External { url: "https://api.example.com".into(), key: Some("sk-TEST\"quote".into()) } },
    ];
    let text = render_caddyfile("beta", &routes);
    print!("{text}");
    assert!(text.contains("http://db.gate") && text.contains("reverse_proxy postgres:5432"));
    assert!(text.contains("header_up Authorization \"Bearer sk-TEST\\\"quote\""));
    assert!(text.ends_with("http:// {\n  respond \"no grant\" 403\n}\n"));
    assert!(render_caddyfile("empty", &[]).ends_with("respond \"no grant\" 403\n}\n"));
    println!("CHECKS PASSED: 2 granted routes, key quoted into header, default 403 no grant (also with 0 grants)");
}
R
echo "gate.rs at $(git -C "$(dirname "$F")" rev-parse --short HEAD), $(sed -n '/^pub enum Upstream/,/^\/\/\/ Routes from grants/p' "$F" | wc -l) lines extracted"
rustc --edition 2021 -A dead_code -o "$T/s" "$T/s.rs" && "$T/s"
