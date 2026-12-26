
## 2. AgentVerse base (L2)

- Licence: Apache-2.0 (AgentVerse-OS/LICENSE:2, README.md:323). agentd's Cargo.toml says MIT, cloudd's says Apache-2.0. Commit 9cf7afa.
- Core language: Rust. Lines: cloudd 16,573, agents 10,360, agentd 8,755 (E0005).
- Build, from AgentVerse-OS/README.md:261-265: desktop npm build; agentd cargo build --release; agents/ui npm build; agents cargo build --release; cloudd cargo build --release. Not built here (cargo metadata --offline exit 101, bench/r001/wf2c1/build_attempt.out).
- Public API: 191 cloudd operations on 161 paths and 79 agents operations (bench/r001/wf2c1/boundary.out; route list bench/r001/w55ef/routes.tsv). cloudd/src/api.rs has 163 .route calls; its OpenAPI document lists 33 handlers.
- Law (E0005): these APIs have no authorization (cloudd/src/api.rs:3). AURORA adds a default-deny role proxy, points CLOUDD_EDGE_CLOUDD_UPSTREAM and CLOUDD_EDGE_AGENTS_UPSTREAM at it (cloudd/src/config.rs:135-136, no fork), judges the /agents/api/core relay by its inner path, and fails the build on an unclassified route. Not covered by this: app, preview, and Coder routes (cloudd owns the edge config), loopback access from 45 Store apps on the host network, and per-desktop scoping. The proxy itself has not been run.

## 3. What ran here (L3)

| experiment | result | rerun |
|---|---|---|
| NOCA approval pause (commit 0807956), scripted model, no VM | 42 passed, 11 subtests passed: no action before approval, denial never runs it, approved action runs once, changed target needs new approval | sh bench/r002/wf2fd/noca_approval.sh (about 30 s with dependency install) |
| AgentVerse gate.rs renderer compiled verbatim with rustc | 2 granted routes, key quoted into headers, default 403 no grant, also with 0 grants | sh bench/r002/wf2fd/gate_spike.sh (about 5 s) |
| Freefall tests and SafetyGate demo (commit a85dec9) | 1209 tests, 0 failures, 12 skipped; destructive and password actions held offline | sh bench/r001/w961d/run.sh (about 35 s) |
| Hover guard (commit de6046f) | browser guard tests 2 of 2; keyword matcher holds 9 of 32 effects, injection matcher 2 of 6; YOLO mode allows before the keyword check (guard.rs:616-617). Corpus of 46 strings written after reading the rules; full judge() not run | sh bench/r001/w9251/run.sh |
| AgentVerse boundary contract | all routes classified, deny by default, relay equivalent (static, over source) | python3 -I bench/r001/wf2c1/boundary.py |

## 4. Licences

LICENSE text of NOCA, OpenShell, LiveKit server, LiveKit agents, and Buzz has the same terms, word for word, as AgentVerse's Apache-2.0 (bench/r002/wf2fd/out/licences.txt). "All rights reserved" at the top of NOCA and OpenShell is the copyright line above the full Apache-2.0 text, so commercial use is allowed. Freefall, Skyfall, and Hover are MIT. Tauri is Apache-2.0 or MIT. This is an engineering reading, not legal advice.

| part | licence | where seen | does it force AURORA code open? |
|---|---|---|---|
| Coder (runs AgentVerse workspaces) | AGPL-3.0 | upstream LICENSE at v2.37.14, fetched; image pinned in bootstrap/coder/docker-compose.yml:25 | No if run unmodified as a separate service over its API. Any change to Coder must be offered to its network users. |
| Komodo (runs AgentVerse stacks) | GPL-3.0 | upstream LICENSE, fetched; bootstrap/komodo/ferretdb.compose.yaml:44 | No as a separate service; offer its source if AURORA ships it. |
| filestash (Store app) | AGPL-3.0 | upstream LICENSE, fetched | No as a separate optional app; do not link or modify it. |
| OnlyOffice (inside filestash compose) | AGPL-3.0 | upstream LICENSE, fetched | Same. Leave it out of the default install. |
| GPL system packages in the NOCA image (bash, git, rsync, wget, and others) | GPL-2.0, GPL-3.0 | NOCA/THIRD_PARTY_DEPENDENCIES.csv | No (separate programs); source offer due when the image is redistributed. |
| eSpeak NG data in Skyfall's optional spoken replies | GPL-3.0-or-later | skyfall/THIRD_PARTY_NOTICES.md:31 | Risk if bundled into an app. Ship without that voice until reviewed. |
| LiveKit turn-detection models | LiveKit Model License (not open source) | agents/MODEL_LICENSE, agents/README.md:335 | No, but usable only with LiveKit Agents. |
| Buzz stack images (pgsty/silo, a MinIO fork; redis:7-alpine) | AGPL-3.0; RSAL or SSPL for Redis 7.4 (from knowledge of upstream, not fetched) | buzz compose files | No as separate services; pin Redis 7.2 or use Valkey, and confirm silo's licence before shipping. |

Not scanned: Rust crate and npm dependency trees of AgentVerse, Buzz, and Tauri; the licences of the other Store apps (978 manifests carry no licence field that was checked); WebKitGTK under Tauri on Linux.

## 5. Plan assumptions that fail

- Buzz's audit log cannot take Work Ledger steps from outside (closed set of 17 actions, no write route): AURORA writes its own signed chain (E0003).
- Hover's five safety questions default to a cloud model, and its keyword rules miss most effects (E0006): the gate is an AURORA service that classifies by declared capability.
- AgentVerse has no authorization, and "talks only through cloudd" must also include the agents service (E0005).

## 6. Checking this matrix

matrixlint.py (E0001, catches 9 of 9 planted defects) is the structural check; gapfind.py alone flags only 1 of them, so its count is not the score basis. Neither proves that a cited line supports the claim: read bench/r002/wf2fd/out/refs.txt.

Open debts: build cloudd, agents, agentd, Buzz, and LiveKit once in a shared cache (channels moves on a run alone; files, terminal, mcp, and flows also need Incus); run the sign-in proxy; run anything needing KVM, a GPU, macOS, or vendor clouds.

## 7. Where entries disagreed, and what was kept

| point | kept | why |
|---|---|---|
| Decide: E0003 says missing | partial | agents/src/api.rs:71-76 and main.rs:114 show AgentVerse's queue of pending decisions with the request body; session permission is api.rs:172. |
| Evolve: E0003 says missing | partial | agents/src/skills.rs:162-165: agent skill proposals that the owner accepts. |
| Terminal, files, gate "not run here": E0002 (rejected) says no hardware block; E0003 says covered | E0003 for terminal and files; gate settled by a run | The features live in Incus project containers, which the charter lists as not testable here, and the referee found no Docker socket and no cached crates. Gate's route generation did run here. |
| Channels: E0003 says covered (not run here) | partial | No container or hardware need; it is only unbuilt. |
| AgentVerse size: E0003 "163 routes", E0005 "191 operations" | both | 163 .route calls in cloudd/src/api.rs hold 191 operations. E0004 (rejected) gave 29 OpenAPI handlers; the recount is 33. |
