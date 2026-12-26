# Round 1 - gate G1 INVENTORY

Roles: EXP 2, MICRO 3, THEO 1, PRED 0
Accepted 4, rejected 2, refuted 0, pruned 0. Active entries: 4.
Validation score: 50 / 100

Accepted:
- E0001 [probe] matrixlint: strict L1 and L4 check; gapfind passes bad rows  (gain 2)
- E0003 [data] 55-row gap matrix: 14 covered, 24 partial, 17 missing  (gain 3)
- E0005 [law] AgentVerse boundary: AURORA must authorize in front of unauthenticated APIs  (gain 2)
- E0006 [probe] Hover guard runs here but its keyword rules miss most effects  (gain 2)

Open questions:
- Licences are settled only for AgentVerse. Open the LICENSE file and package manifests of NOCA, OpenShell, Freefall, Skyfall, Hover, Buzz, LiveKit server, LiveKit agents, and Tauri in the bench clones. NOCA and OpenShell LICENSE files begin with 'All rights reserved': read the full text and say whether commercial use is allowed. Name every copyleft part (for example AGPL store apps such as OnlyOffice) and say whether using it would force AURORA's own code open.
- The people, groups, and agents rows cite Buzz kind constants that show a profile kind and a group chat message kind, not the capability. Find Buzz source lines that show identity keys (key pairs or signed events), group membership (add or remove member, roles), and agents joining a group as members, and give path and line for each so a referee can open them.
- Several partial and missing rows (inbox, calendar, decide, admincenter, and others) name an AURORA service but no adopted public interface it builds on, and some say 'absence only'. For every non-covered row, name the exact interface (route, API, event kind, or config) the service would use, with path and line, and carry in the authorization proxy finding for AgentVerse's unauthenticated cloudd and agents APIs.
- The workers row cites only NOCA and OpenShell README lines and omits the approval pause. Find NOCA and OpenShell source (not only READMEs) that shows a task run inside a sandbox and a pause that waits for a person's approval, give path and line, and label what needs KVM or a GPU as not run here with the reason. Also settle the conflict on terminal, files, and gate: one audit says the 'not run here' label lacks a hardware reason there.
