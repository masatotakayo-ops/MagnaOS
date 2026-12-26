"""Plug for the second worker shape (tests/stub_worker.py, MOCK). Copied over aurora_slice/worker.py."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tests"))
import stub_worker
sys.path.pop(0)
from . import mocks

mocks.MOCKED = ("NOCA worker (MOCK stub_worker.Port, a generator; no real NOCA or desktop)",) + mocks.MOCKED[1:]

def connect(story, world, use, jail):
    w = stub_worker.Port(story["folder"], story)
    w.keep(world)
    w.hands = use                                    # this worker runs no program of its own
    return w
