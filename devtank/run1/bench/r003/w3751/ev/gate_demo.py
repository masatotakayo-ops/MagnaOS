"""Ask Freefall's SafetyGate (no model, no network) about five desktop actions."""
import asyncio
from freefall.commands import Command, parse_line
from freefall.safety import SafetyGate

async def main():
    gate = SafetyGate(platform="macos")
    for line in ['open Notes', 'press cmd+delete', 'press cmd+q', 'type "my password is hunter2"', 'press return']:
        p = parse_line(line)
        cmd = getattr(p, "command", p)
        if not isinstance(cmd, Command):
            print(f"{line:40} -> not parsed: {p!r}"[:150]); continue
        v = await gate.assess(cmd)
        print(f"{line:40} -> action={v.action} backend={v.backend!r} reason={v.reason!r}")

asyncio.run(main())
