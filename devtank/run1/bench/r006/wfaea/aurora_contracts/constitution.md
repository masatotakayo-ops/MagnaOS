# AURORA OS Constitution

Made from the Spec Kit constitution template. Every spec, plan, task, contract, and line of code in the devtank follows it.

## Core Principles

### I. Operable by asking (non-negotiable)
Every feature and every app is fully operable by asking AURORA, by text and by voice. A screen action without an equivalent assistant action is a defect. Every contract that exposes an action also exposes it to the assistant.

### II. Adopt first, write only the glue
Use an adopted component through its public interfaces before writing anything. Nothing is written from scratch until a reuse-first search for it is cached and shows nothing suitable. Adopted components are pinned and adapted from outside, and their cores are never forked.

### III. One safety gate for every effect
Every effect (send, delete, pay, change access, enter credentials, and any write outside a project) passes the same five-question gate and policy, and is held for a person when the policy says so. Every path to an effect passes the gate, including tool calls, session relays, file writes, and direct routes. An unauthenticated call to any adopted interface is refused at AURORA's front gate.

### IV. Test first, evidence always
A contract is code with a test that fails when the contract is broken. Work counts only with evidence a referee can re-run with one command. Results that could not run here (GPU, KVM, Incus, macOS, or cloud services) say "not run here" and why.

### V. Sovereign by default
Data, keys, and models stay on the company's server. Cloud models are only for unclassified work, labelled, and set per desktop. Air-gapped mode must keep working with no internet.

### VI. Licences that allow selling
No part may force AURORA's own code open. Copyleft parts are not bundled. Where a component needs one (for example the GPL service archives of NOCA), the installation package downloads it from its publisher automatically during setup, with no customer step, after legal review. Redis is pinned to 7.2, a version under a permissive licence.

## Owner's working rules

### No build on open decisions
When the owner gives the go-ahead to implement, first list every unfinished or unresolved decision and ask for an answer on each one. Start work only when each decision is answered or explicitly deferred. The decision register is the "Decisions" checklist in the MagnaOS Proposal doc: <https://claude.ai/artifact/BqQ4YbXz3BPnfZhF7xjv6g>. Any unticked item is open. New open questions are added to that list, and an item is ticked only when the owner has decided it. A cell that meets an open decision writes a note marked DECISION, and that track waits.

### A live progress view from the start
From the moment the build starts, one progress view for the whole project updates on its own as work completes. It shows overall percentage complete, each phase and milestone, what is running now, what is blocked, and what is waiting on a decision. It is never updated by hand at the end, and it is never allowed to go stale.

## Standing orders
Find practical ways to decrease costs while making sure quality is not affected. Speed is paramount. The current scope is gates G1 to G3, and G4 to G7 wait for the real server. Accepted masters are committed and pushed to the development branch only, never to main, with no pull requests unless asked. Only reversible technical choices may be decided automatically after 10 minutes, and product decisions go to the register. Each run ends with one short narrated explainer film.

## Terms and brand
Workspace: one company's or one person's whole AURORA, named after them. Desktop: a division of the workspace (Plant, Finance, or Personal). Server: the hardware. Visible text follows the Magna AI voice and visual rules: no em dashes, no slashes as punctuation, the Oxford comma, plain words, no banned words, Inter 500 and 600, and DM Mono for data. Pro mode is for everyone, and HUMAIN Signature greets new users.

## Workflow
Spec, plan, and tasks come first for every feature (Spec Kit templates), then contracts and tests, then code. Every round converges to one master.

## Governance
This constitution comes from the owner's working rules and decisions. Only the owner changes it. The register of decisions is the source of truth when they disagree. A change to this file is accepted only together with the matching change to its contract test.

**Version**: 1.1.0 | **Ratified**: 2026-12-26 | **Last Amended**: 2026-12-26
