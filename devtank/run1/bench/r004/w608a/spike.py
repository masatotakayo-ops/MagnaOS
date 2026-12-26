"""Stand-in AURORA calls Freefall's own MCP tools against its own brain and a mock desktop client."""
import asyncio, io, json, os, struct, sys, tempfile, time
os.environ["HOME"] = tempfile.mkdtemp()
for k in [k for k in os.environ if k.startswith("FREEFALL_") or k.endswith("_API_KEY")]: del os.environ[k]
PORT = 18765; os.environ["FREEFALL_PORT"] = str(PORT)
import websockets
from PIL import Image
from freefall.config import load_config
from freefall.server import serve
from freefall.mcp import Bridge, build

buf = io.BytesIO(); Image.new("RGB", (1280, 800), "white").save(buf, "JPEG")

async def client(got, ready):
    async with websockets.connect(f"ws://127.0.0.1:{PORT}/v1/session") as ws:
        await ws.send(json.dumps({"type": "session.create", "data": {"client": "mock/1", "modes": ["dry-run"],
            "mode": "dry-run", "input_backend": "dry-run", "capabilities": [],
            "displays": [{"id": 1, "width_pt": 1280, "height_pt": 800, "scale": 1, "origin": [0, 0]}]}}))
        async def frames():
            seq = 0
            while True:
                seq += 1
                await ws.send(json.dumps({"type": "media.frame.meta", "data": {"seq": seq, "width": 1280,
                    "height": 800, "display": 1, "scale": 1, "changed_rect": []}}))
                await ws.send(struct.pack(">BdI", 1, time.monotonic(), seq) + buf.getvalue())
                await asyncio.sleep(0.2)
        f = None
        try:
            async for m in ws:
                e = json.loads(m)
                got.append(e)
                if e["type"] == "session.created":
                    f = asyncio.create_task(frames()); ready.set()
                if e["type"] == "computer.commands":
                    await ws.send(json.dumps({"type": "computer.command.results", "data": {"results": [
                        {"cmd_id": c["cmd_id"], "ok": True, "at": 1.0,
                         "observed": {"via": "dry-run", "planned": [c["line"]]}} for c in e["data"]["cmds"]]}}))
        finally:
            if f: f.cancel()

async def one(bridge, op, **kw):
    try:
        r = await asyncio.wait_for(bridge.call(op, **kw), 8)
        if isinstance(r, dict) and "jpeg" in r: r = dict(r, jpeg=f"<{len(r['jpeg'])} b64 chars>")
        return f"ok {r}"
    except Exception as e:
        return f"{type(e).__name__}: {e}"[:200]

async def main():
    up = asyncio.Event()
    brain = asyncio.create_task(serve("127.0.0.1", PORT, load_config(), up.set))
    await asyncio.wait_for(up.wait(), 20)
    print("TOOLS", [t.name for t in await build().list_tools()])
    got, ready = [], asyncio.Event()
    c1 = asyncio.create_task(client(got, ready)); await asyncio.wait_for(ready.wait(), 10); await asyncio.sleep(0.6)
    b = Bridge()
    print("A observe :", await one(b, "observe"))
    print("A act     :", await one(b, "act", lines=["click 640 360"]))
    print("A client got:", [(c["line"], c["mode"]) for e in got if e["type"] == "computer.commands" for c in e["data"]["cmds"]])
    print("A drive   :", await one(b, "set_mode", mode="drive"))
    print("A local fallback used:", b.local is not None)
    got2, r2 = [], asyncio.Event()
    c2 = asyncio.create_task(client(got2, r2)); await asyncio.wait_for(r2.wait(), 10)
    print("B two clients :", await one(b, "tasks"))
    for t in (c1, c2): t.cancel()
    await asyncio.sleep(1.0)
    b2 = Bridge()
    print("C no client tasks  :", await one(b2, "tasks"))
    print("C no client observe:", await one(b2, "observe"))
    print("C local fallback used (session on the brain host):", b2.local is not None,
          "| owner session:", getattr(b2.local, "owner", None))
    await b2.close(); brain.cancel()

asyncio.run(main())
