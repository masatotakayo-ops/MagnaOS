# feature id -> (class, [(file relative to bench clones, line, text that must be on that line)], why / what is missing)
# class NRH = may be labelled "not run here"; RUNNABLE = no hardware block, so the label is not allowed;
# NOSOURCE = nothing in any clone to cite, so the row must be "missing".
A="AgentVerse-OS/"
ROWS = {
 "projects":("NRH",[(A+"templates/incus/main.tf",324,'resource "incus_instance" "workspace"'),(A+"cloudd/src/api.rs",133,'"/projects"')],"kvm,incus"),
 "vscode":("NRH",[(A+"templates/incus/main.tf",207,'module "code-server"')],"incus"),
 "workers":("NRH",[("NOCA/internal/vm/manager.go",43,"type Multipass interface")],"kvm,multipass"),
 "wall":("NRH",[("NOCA/internal/vmdashboard/server.go",55,'"/api/vms"')],"kvm,multipass"),
 "backups":("NRH",[(A+"cloudd/src/backup.rs",148,'"snapshot", "-r"')],"zfs"),
 "updates":("NRH",[(A+"cloudd/src/updates.rs",373,'Command::new("systemd-run")'),(A+"cloudd/src/updates.rs",585,"fn rollback_update")],"systemd"),
 "store":("NRH",[(A+"cloudd/src/api.rs",242,'"/apps/{name}/install"'),(A+"cloudd/src/docker.rs",36,"connect_with_unix")],"docker_daemon"),
 "deskagent":("NRH",[("skyfall/swift/Package.swift",7,".macOS(.v27)"),("skyfall/swift/Sources/SkyfallSession/AgentRelay.swift",161,'"look"'),("skyfall/swift/Sources/SkyfallSession/AgentRelay.swift",248,'tool("stop"')],"macos (Skyfall half only; Freefall core imports and runs on Linux)"),
 "models":("NRH",[(A+"cloudd/src/llm.rs",2,"custom address like Ollama"),(A+"cloudd/src/tests.rs",857,"http://ollama:11434")],"gpu (large local models; the gate route itself is testable)"),
 "terminal":("RUNNABLE",[(A+"agentd/src/pty.rs",73,"native_pty_system()")],"agentd is Rust with a Linux pty; only the Incus placement is blocked"),
 "files":("RUNNABLE",[(A+"cloudd/src/api.rs",274,'"/files/{root}/list"')],"plain HTTP routes over host directories"),
 "gate":("RUNNABLE",[(A+"cloudd/src/gate.rs",1,"Project gate")],"route generation is Rust code; only the live Caddy container needs Docker"),
 "network":("RUNNABLE",[(A+"bootstrap/host/install-host.sh",72,"install_tailscale()")],"Tailscale or Headscale need no GPU or KVM; no tailnet account here; Headscale has no source in any clone"),
 "teach":("RUNNABLE",[("freefall/src/freefall/tasks/routines.py",166,"class Recording"),("freefall/src/freefall/server/dispatch.py",773,"self.recording.acknowledge(cmd, hit)")],"records the agent's own commands, not a person's demonstration (teach_probe.py)"),
 "integrations":("NOSOURCE",[],"no Teams, Zoom meetings, or Webex client in any clone"),
 "calendar":("NOSOURCE",[],"no Outlook or Google calendar client in any clone"),
}
# patterns that would show a connector source exists (grep over every clone's code)
ABSENT = {"integrations":r"graph\.microsoft\.com/v1\.0/(teams|chats)|api\.zoom\.us/v2/(meetings|users|chat)|webexapis\.com",
          "calendar":r"graph\.microsoft\.com/v1\.0/(me|users)/[^\"' ]*(events|calendar)|googleapis\.com/(auth/)?calendar|caldav"}
