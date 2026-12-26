"""Run from this folder: sh run.sh. Uses the real Freefall MCP server over stdio and the
real brain control socket handler; only the app session behind it is a recorder."""
import asyncio, json, os, re, sys, tempfile
from pathlib import Path
B = Path("/tmp/claude-0/s/810509977660/bench")
W = Path(__file__).resolve().parent
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from freefall.commands import parse_line, VERBS
from freefall.server import Hub, socket_path
from contract import TOOLS, STEP_VERBS, Kind, decide

fails = []
def check(name, ok, extra=""):
    print(("ok   " if ok else "FAIL ") + name + (" " + extra if extra else ""))
    if not ok: fails.append(name)

def skyfall_tools(src):
    listed = re.findall(r'\btool\(\s*"(\w+)"', src)
    return listed

def skyfall_enum(src):
    m = re.search(r"enum Tool: String[^{]*\{ case ([^}]*?) \}", src)
    return [c.strip() for c in m.group(1).split(",")]

class Recorder:
    def __init__(self): self.calls = []
    async def call(self, op, **args):
        self.calls.append((op, args))
        return {"run_task": {"task_id": 7}, "act": ["ok"], "stop": {"stopped": True},
                "tasks": []}.get(op, {"ok": True})

async def main():
    sky = B / "skyfall/swift/Sources/SkyfallSession"
    relay = (sky / "AgentRelay.swift").read_text()
    listed = skyfall_tools(relay)
    enum = skyfall_enum((sky / "AgentLink.swift").read_text())
    print("skyfall tools/list (source, not run here):", listed)
    check("skyfall contract == listed tools", set(listed) == set(TOOLS["skyfall"]) and len(listed) == 9)
    check("skyfall socket enum == listed + connect", set(enum) == set(listed) | {"connect"})
    planted = relay.replace('tool("stop"', 'tool("shell", "x", "y", readOnly: false), tool("stop"')
    check("planted tenth tool is caught", set(skyfall_tools(planted)) != set(TOOLS["skyfall"]))

    home = Path(os.environ["HOME"])
    hub, app = Hub(cfg=None), Recorder()
    hub.sessions.add(app)
    path = socket_path(8765)
    assert str(path).startswith(str(home))
    server = await asyncio.start_unix_server(hub.control, path)
    params = StdioServerParameters(command=sys.executable, args=["-B", "-m", "freefall", "mcp"], env=dict(os.environ))
    async with stdio_client(params) as (r, w), ClientSession(r, w) as s:
        await s.initialize()
        live = {t.name: sorted(t.inputSchema.get("properties", {})) for t in (await s.list_tools()).tools}
        print("freefall tools/list (run here):", json.dumps(live))
        check("freefall contract == live tools", set(live) == set(TOOLS["freefall"]) and len(live) == 9)

        async def relay_call(tool, args, el=None):
            kind, why = decide("freefall", tool, args, parse_line, el)
            if kind in (Kind.REFUSE, Kind.UNKNOWN):
                return kind
            await s.call_tool(tool, args)
            return kind
        refused = [("freefall_run_task", {"text": "email the report"}),
                   ("freefall_point", {"instruction": "Click Send"}),
                   ("freefall_decide", {"questions": []}),
                   ("freefall_set_mode", {"mode": "drive"}),
                   ("freefall_shell", {"cmd": "ls"}),
                   ("freefall_act", {"lines": ["click 1 1", "click 2 2"]}),
                   ("freefall_act", {"lines": ['point "Click the Send button"']}),
                   ("freefall_act", {"lines": ['task add "email the report"']}),
                   ("freefall_act", {"lines": ["click 1 1\nclick 2 2"]}),
                   ("freefall_act", {"lines": ["please send it"]}),
                   ("freefall_act", {"lines": ["copy 0 0 50 50"]})]
        got = [await relay_call(t, a) for t, a in refused]
        check("11 refused calls reach the app 0 times", not app.calls and all(k in (Kind.REFUSE, Kind.UNKNOWN) for k in got), "reached=%d" % len(app.calls))
        ok = [("freefall_act", {"lines": ["click 10 20"]}), ("freefall_act", {"lines": ['type "hi"']}),
              ("freefall_act", {"lines": ["press cmd+return"]}), ("freefall_stop", {}), ("freefall_tasks", {})]
        for t, a in ok: await relay_call(t, a)
        check("5 allowed calls arrive unchanged", [c[0] for c in app.calls] == ["act", "act", "act", "stop", "tasks"]
              and [c[1].get("lines") for c in app.calls[:3]] == [a["lines"] for _, a in ok[:3]])

        # What the refusals are worth: the same tools work without the relay.
        app.calls.clear()
        await s.call_tool("freefall_run_task", {"text": "email the report"})
        reader, writer = await asyncio.open_unix_connection(path)
        writer.write(b'{"op":"run_task","text":"email the report"}\n'); await writer.drain()
        raw = json.loads(await reader.readline()); writer.close()
        print("direct socket reply:", raw, "app calls:", app.calls)
        check("bypass: same-user process starts a planner task without the relay", len(app.calls) == 2)
    server.close()
    for l in ('point "Click the Send button"', 'task add "email the report"'):
        print("Freefall's own parser accepts as an act line:", l, "->", parse_line(l).verb)
    used = {v for v in STEP_VERBS if not v.startswith("el_")}
    check("step verbs are real parser verbs", used <= VERBS)
    print("parser verbs:", len(VERBS), "forwarded:", len(used), "plus 3 element forms")
    print("FAILS:", fails); sys.exit(1 if fails else 0)

asyncio.run(main())
