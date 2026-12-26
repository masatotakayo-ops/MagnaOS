"""Put the second-shape stub where the slice builds its worker, in this and every child process:
PYTHONPATH=tests/swap AURORA_WORKER=stub python3 -m pytest tests     (no file of the slice changes)"""
import os, sys
if os.environ.get("AURORA_WORKER") == "stub":
    _tests = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sys.path[:0] = [os.path.dirname(_tests), _tests]
    from aurora_slice import mocks
    import stub_worker
    mocks.StandIn, mocks.MockNoca = mocks.MockNoca, stub_worker.Port
    del sys.path[:2]
