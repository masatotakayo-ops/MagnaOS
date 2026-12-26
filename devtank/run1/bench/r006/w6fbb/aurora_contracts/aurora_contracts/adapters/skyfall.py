"""Skyfall (Mac desktop agent, stdio MCP, 9 tools). Source only, not run here."""
from .base import BaseAdapter, read, act

R = "swift/Sources/SkyfallSession/AgentRelay.swift"
def tool(n, title): return (R, '"%s", "%s"' % (n, title))

class Adapter(BaseAdapter):
    name, version = "skyfall", "04da3e6"
    OPS = {"look": read("look", tool("look", "Read the screen")),
           "screenshot": read("screenshot", tool("screenshot", "Look at a picture")),
           "click": act("click", ["input"], tool("click", "Click")),
           "type": act("type", ["input"], tool("type", "Type text")),
           "press": act("press", ["input"], tool("press", "Press a key")),
           "scroll": act("scroll", ["input"], tool("scroll", "Scroll")),
           "drag": act("drag", ["input"], tool("drag", "Draw or drag")),
           "open": act("open", ["input"], tool("open", "Open an app or a page")),
           "stop": act("stop", ["write"], tool("stop", "Stop"))}
