# AURORA OS Constitution

Made from the Spec Kit constitution template. Every spec, plan, task, contract, and line of code in the devtank follows it.

## Core Principles

### I. Operable by asking (non-negotiable)
Every feature and every app is fully operable by asking AURORA, by text and by voice. A screen action without an equivalent assistant action is a defect. Every contract that exposes an action also exposes it to the assistant.

### II. Adopt first, write only the glue
Use an adopted component through its public interfaces before writing anything. Nothing is written from scratch until a reuse-first search for it is cached and shows nothing suitable. Adopted components are pinned and adapted from outside; their cores are never forked.

### III. One safety gate for every effect
Every effect (send, delete, pay, change access, enter credentials, any write outside a project) passes the same five-question gate and policy, and is held for a person when the policy says so. Deny by default: an unauthenticated call to any adopted interface is refused at AURORA's front gate.

### IV. Test first, evidence always
A contract is code with a test that fails when the contract is broken. Work counts only with evidence a referee can re-run with one command. Results that could not run here (GPU, KVM, Incus, macOS, cloud services) say "not run here" and why.

### V. Sovereign by default
Data, keys, and models stay on the company's server. Cloud models only for unclassified work, labelled, set per desktop. Air-gapped mode must keep working with no internet.

### VI. Licences that allow selling
No part may force AURORA's own code open. Copyleft parts are not bundled; where a component needs one (for example NOCA's GPL service archives), the installation package downloads it from its publisher automatically during setup. Redis is pinned to a version under a permissive licence.

## Terms and brand
Workspace: one company's or one person's whole AURORA, named after them. Desktop: a division of the workspace (Plant, Finance, Personal). Server: the hardware. Visible text follows the Magna AI voice and visual rules: no em dashes, no slashes as punctuation, the Oxford comma, no banned words, plain words, Inter 500 and 600, and DM Mono for data. Pro mode for everyone; HUMAIN Signature greets new users.

## Workflow
Spec, plan, tasks per feature (Spec Kit templates), then contracts and tests, then code. Converge every round. Nothing is built on an open decision in the owner's register; a cell that meets one writes a note marked DECISION and that track waits.

## Working rules and standing orders

- Open decisions: when the owner gives the go-ahead, first list every unfinished or unresolved decision and ask for an answer on each. Start only when each is answered or explicitly deferred.
- Register: the "Decisions" checklist in the MagnaOS Proposal, https://claude.ai/artifact/BqQ4YbXz3BPnfZhF7xjv6g. Any unticked item is open. Add new questions there and tick only what the owner decided.
- Live progress: from the start of the build, one progress view shows overall percentage, each phase and milestone, what is running, what is blocked, and what is waiting on a decision. It updates on its own, is never updated by hand at the end, and never goes stale.
- Cost and speed: find practical ways to decrease cost while quality is not affected. Speed is paramount.
- Scope: G1 to G3 now, and G4 to G7 once the real server is in place.
- Git: accepted masters are committed and pushed to the development branch only, never to main, with no pull requests unless asked.
- Auto-decisions: only reversible technical choices may be decided after 10 minutes. Product decisions go to the register and pause only that track.
- Calibration: report measured cost per round before scaling the swarm.
- Film: one short narrated explainer film at the end of each run.
- NOCA: legal review, never bundle the GPL service archives, let the installation package download them from NVIDIA during setup with no customer step, and keep NOCA behind the worker adapter.

## Governance
This constitution comes from the owner's working rules and decisions. Only the owner changes it. The register of decisions is the source of truth when they disagree.

**Version**: 1.1 | **Ratified**: 2026-12-26 | **Last Amended**: 2026-12-26
