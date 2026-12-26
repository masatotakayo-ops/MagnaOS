"""AURORA-owned stand-in for livekit-local-inference. No LiveKit model code or weights.
Supplies only the names livekit-agents imports at load time; using a model raises."""

VAD_WINDOW_SAMPLES = 512
EOT_MAX_SAMPLES = 16000 * 8
EOT_THRESHOLDS: dict[str, float] = {"en": 0.5}  # placeholder, read by the default TurnDetector()


class _Absent:
    def __init__(self, *a, **k):
        raise RuntimeError("LiveKit local models are not shipped: pass vad= and turn_detection=")


VAD = EOT = _Absent


def init_vad():
    raise RuntimeError("not shipped")


init_eot = init_vad
