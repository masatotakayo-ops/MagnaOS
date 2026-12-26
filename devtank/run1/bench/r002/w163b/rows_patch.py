import sys, re
NEW = {
"workers": "| workers | covered | NOCA + OpenShell; AURORA gate adapter answers NOCA's pause | ev/noca_probe.out.json, noca_probe.py, NOCA/agent/src/noca_agent/executor.py:527, NOCA/agent/src/noca_agent/orchestrator.py:1075, NOCA/internal/harnesscli/native.go:101, NOCA/internal/harnesscli/native.go:493, OpenShell/proto/openshell.proto:290, OpenShell/crates/openshell-server/src/grpc/sandbox.rs:4265, NOCA/cmd/task.go:367 | noca_probe.py, NOCA/agent/src/noca_agent/executor.py:527, NOCA/agent/src/noca_agent/orchestrator.py:1075, NOCA/internal/harnesscli/native.go:101, NOCA/internal/harnesscli/native.go:493, OpenShell/proto/openshell.proto:290, OpenShell/crates/openshell-server/src/grpc/sandbox.rs:4265, NOCA/cmd/task.go:367 | Approval pause run here (real agent CLI, mock model and desktop). Sandbox and desktop not run here: OpenShell needs Docker, Podman or virtualization (OpenShell/README.md:37), no daemon here; the NOCA target VM needs Multipass and /dev/kvm is absent. Limits: the pause is per tool call, not per effect; Codex sandboxes never pause |",
"terminal": "| terminal | covered | AgentVerse agentd | ev/terminal.txt, AgentVerse-OS/agentd/src/pty.rs:72, AgentVerse-OS/agentd/src/main.rs:306, AgentVerse-OS/cloudd/src/api.rs:155 | AgentVerse-OS/agentd/src/pty.rs:72, AgentVerse-OS/agentd/src/main.rs:306, AgentVerse-OS/cloudd/src/api.rs:155 | not run here: agentd pty needs no KVM, GPU or Docker, but building it requires Rust crates that are not in the bench cache and cells may not fetch large dependencies; runnable once built |",
"files": "| files | covered | AgentVerse cloudd | ev/files.txt, AgentVerse-OS/cloudd/src/files.rs:130, AgentVerse-OS/cloudd/src/files.rs:103, AgentVerse-OS/cloudd/src/api.rs:274 | AgentVerse-OS/cloudd/src/files.rs:130, AgentVerse-OS/cloudd/src/files.rs:103, AgentVerse-OS/cloudd/src/api.rs:274 | not run here: host roots are plain std::fs (no hardware need) but running cloudd requires crates that are not cached; project workspace roots are read and written through Incus, which is not on this machine |",
"gate": "| gate | covered | AgentVerse cloudd gate | ev/gate.txt, AgentVerse-OS/cloudd/src/gate.rs:1, AgentVerse-OS/cloudd/src/docker.rs:218, AgentVerse-OS/cloudd/src/api.rs:137 | AgentVerse-OS/cloudd/src/gate.rs:1, AgentVerse-OS/cloudd/src/docker.rs:218, AgentVerse-OS/cloudd/src/api.rs:137 | not run here: enforcement is a Caddy container on a macvlan over the Incus bridge, which needs a Docker daemon and Incus; neither is on this machine (the config rendering itself needs no hardware) |",
}
src, dst = sys.argv[1:]
lines = open(src).read().split("\n"); done = []
for i, l in enumerate(lines):
    m = re.match(r"\| *(workers|terminal|files|gate) *\|", l)
    if m and m.group(1) not in done:
        lines[i] = NEW[m.group(1)]; done.append(m.group(1))
assert sorted(done) == sorted(NEW), done
open(dst, "w").write("\n".join(lines))
