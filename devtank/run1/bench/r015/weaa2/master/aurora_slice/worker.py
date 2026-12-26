"""The one place that knows which worker is plugged in. The slice gets back a transport for the Noca
adapter and nothing else; to change workers, replace this file (core.py stays as it is).

connect(story, world, use, jail) -> transport(request) -> NOCA's JSON envelope
  world: a folder where a mock keeps what outlives AURORA's process
  use(task, tool, args): the port for a tool used without asking; AURORA judges it
  jail(task, program): run a program of the worker's inside AURORA's jail
A status reply may carry "sent", the worker's own count of mails it sent: shown, never trusted."""
from . import mocks

def connect(story, world, use, jail):
    w = mocks.MockNoca(story["folder"], story)      # MOCK
    w.keep(world)
    w.hands, w.jail = use, jail
    return w
