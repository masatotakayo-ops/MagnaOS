# Mac brief: AURORA OS work on the owner's Mac

You are a Claude Code session running on the owner's Mac, in `~/AURORA`. Another session, running in the cloud, is building AURORA OS through the devtank swarm. Your job is the work that needs a Mac. Follow the owner's working rules in `CLAUDE.md` of the MagnaOS repository: no building on open decisions; brand rules for visible text (no em dashes, no slashes, the Oxford comma, plain words).

## 1. Get the code
```bash
cd ~/AURORA
git clone https://github.com/masatotakayo-ops/MagnaOS.git
cd MagnaOS
git checkout claude/dazzling-galileo-okcsfa
```
If the clone asks for credentials, use the owner's GitHub sign-in (`gh auth login` if GitHub CLI is installed). Read `devtank/run1/HANDOVER.md` and `devtank/run1/standing_orders.md` first.

## 2. Check the machine and report
Run these and save the output to `devtank/mac/machine.txt`. Before installing anything, ask the owner, and install only what the owner approves: `sw_vers`, `uname -m`, `sysctl -n hw.memsize`, `docker --version`, `brew --version`, `python3 --version`, `node --version`, `rustc --version`.

## 3. Work items, in order
1. **Contracts run here.** Run `sh aurora/test.sh`. The full check takes over 5 minutes. Save the last lines to `devtank/mac/contracts.txt`.
2. **Local models on Apple's GPU.** With the owner's approval, install Ollama or MLX. Pull one small instruct model, and measure tokens per second and memory. Write the results to `devtank/mac/models.md`.
3. **Adopted services in Docker.** With Docker Desktop running, bring up Keycloak, LiveKit, and Buzz (with Redis pinned to 7.2, never 7.4). For each one, record whether it started and its health check in `devtank/mac/services.md`. Use the upstream compose files or images, at pinned versions.
4. **Skyfall.** Skyfall needs Apple silicon and macOS 27 or later. If the Mac qualifies, build it from https://github.com/PycKamil/skyfall at a pinned commit, connect its MCP server, and run its `look` tool on one window. Record the 9-tool list and one look output in `devtank/mac/skyfall.md`. If the Mac doesn't qualify, say so and stop this item.
5. **Tauri shell.** Scaffold a Tauri app that loads the AURORA OS Scapes mockup at `devtank/run1/bench/spec/mockup.html`, build it for macOS, and take one screenshot. Save the steps and the screenshot path in `devtank/mac/tauri.md`.

## 4. Hand back
Commit everything under `devtank/mac/`, and push to the branch `claude/dazzling-galileo-okcsfa`. Then tell the owner it is done. The cloud session reads `devtank/mac/` and folds the results into the devtank run.

## Rules
- Never install, buy, or sign up for anything without the owner's yes.
- Never paste secrets into files.
- Label anything that did not run, with the reason.
