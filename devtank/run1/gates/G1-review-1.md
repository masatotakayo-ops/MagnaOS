# Gate G1 INVENTORY - FAILED

Sealed checks passed: 4 of 7. Round 3. 2026-12-26 00:29

# Gate G1 examiner report

Artifact judged: E0013, `bench/r003/w0563/MASTER.md` (55 rows; headline 11 covered, 29 partial, 15 missing). Other entries were read as supporting evidence only. All reruns were done on a copy in `/tmp/claude-0/s/810509977660/scratchpad/g1x`, one at a time. Clone root: `/tmp/claude-0/s/810509977660/bench`.

## Sealed checks

S1 FAIL. The licences are right: LiveKit agents is Apache-2.0 (`agents/LICENSE`, `agents/livekit-agents/pyproject.toml:10`), and Tauri is Apache-2.0 or MIT (`tauri/Cargo.toml:44`, `tauri/LICENSE-APACHE-2.0`, `tauri/LICENSE-MIT`). But the master cites no clone path for either one. It points only to the summary `ev/prior/licences.txt`, and gives no path at all for Tauri. The master's NOCA GPL row lists 4 packages, "bash, git, rsync, wget, and others", citing `NOCA/THIRD_PARTY_DEPENDENCIES.csv`. That file holds 24 GPL or LGPL lines, including 16 GPL-only packages (gnupg, iproute2, iptables, BusyBox, make, gcc, and more). It also lists 8 LGPL parts (websockify and python3-websockify LGPL-3.0, procps, util-linux, libgcrypt, libgpg-error, libblkid, and libmount), and the master names none of them.

S2 PASS. The meetings row cites `agents/livekit-agents/livekit/agents/voice/agent_session.py:405`, the `AgentSession` class. In that same file, `start(room=...)` (lines 929 to 986) attaches the agent to a room, and line 1145 builds `RoomIO(room=room, agent_session=self)`. So the cited path does show an agent joining a room as a participant. The line anchor points at the class, not the join, and the two `roomservice.go` lines (82 CreateRoom, 194 ListParticipants) show room management only.

S3 FAIL. Freefall's message format is cited correctly. `freefall/protocol/README.md:4` gives one WebSocket per session, and lines 5 to 7 give the `{type, id, session, ts, data}` envelope. Skyfall's MCP tool list is not in the matrix. The deskagent row cites only `skyfall/swift/Package.swift:7`, the macOS platform line, but the source has an MCP relay (`skyfall/swift/Sources/SkyfallSession/AgentLink.swift:7`, `AgentRelay.swift`) that the master never opens.

S4 FAIL. The architecture document (`bench/spec/architecture.md:391,394`) builds the Admin center on Keycloak, Buzz memberships, AgentVerse grants, and the settings service. The settings row gets the AgentVerse side right (`/api/settings/desktop`, `/agents/api/settings`, `/api/apps/{name}/settings`), and it says AURORA must write scopes, locks, search, history, and undo. It names no Keycloak part, though "who may change it" depends on Keycloak roles. The admincenter row names Keycloak users and groups and two Buzz kinds. It then says only "AgentVerse has no user accounts" and leaves out the AgentVerse grants that the architecture says the Admin center is built on. It also does not list what AURORA must write: lifecycle, the permissions matrix, delegated admins, and policy locks.

S5 PASS, 6 of 6. A system random draw picked terminal, workers, store, files, projects, and mcp. `proofs.py` on the copy exits 0, with 11 of 11 covered rows passing. The draw scored terminal 7 of 7 links, workers 5 of 5, store 6 of 6, files 7 of 7, projects 4 of 4, and mcp 8 of 8. I opened every cited line, and each matches its claim. Examples: `NOCA/cmd/task.go:367-368` is the Codex sandbox approval rule, `OpenShell/proto/openshell.proto:48` and `:290` are CreateSandbox and ExecSandbox, and `noca_approval.txt` reads 42 passed with 11 subtests passed. I counted 978 Store manifests in the clone myself.

S6 PASS. With evidence roots set to the run folder and the clones, `gapfind.py` reports 0 rows "not in the matrix", 0 "evidence not found", and `GAPS covered=11 partial=29 missing=15`, which matches the headline. matrixlint agrees: rows=55, features=55, and 0 errors. One caveat: run exactly as the charter writes it, with no `--roots`, gapfind reads 0, 40, and 15. That happens because it resolves the bench paths against the matrix file's own folder. Even then no row is missing from the matrix.

S7 PASS, 0 of 8 wrong. Each row I checked matches its cited path:

- languages: `define.ts:4` lists en, ru, uk, and es only.
- engines: `engines.rs:41-60` defines 6 engines.
- budgets: `budgets.rs:60-69` covers total or workspace scope with warn or stop.
- ledger: `buzz-audit/src/action.rs` has a closed set of 17 actions.
- wall: `vmdashboard/server.go:55,197,247-262` gives a VM list on a loopback-only address.
- deskagent: `cli.py:1722` defaults to 127.0.0.1, and `server/__init__.py:147-148` checks the owner proof.
- updates: `updates.rs:585-600` rollback restores only the binary.
- setup: `api.rs:283-286` holds the setup, tailscale login, edge-host, and done routes.

Side note, not a capability error: the files row is marked covered while its own note says there is no cross-project copy or search, and that the host routes have no hardware block. That contradicts the master's status rule.

## Kill criteria

- Feature impossible by any route: not met. Every missing or partial row names an AURORA service and an outside interface. Events and integrations have no interface in any clone, but they can be built from the AgentVerse event stream (`api.rs:372`) and the vendors' public APIs. Nothing is shown impossible.
- AgentVerse cannot serve as base: not met. It is Apache-2.0 (`AgentVerse-OS/LICENSE:2`), which allows commercial use, and its core is Rust services meant for Linux with Incus. Running it under KVM was not testable here, and nothing shows it cannot run.

RESULT passed=4 total=7 killed=no
