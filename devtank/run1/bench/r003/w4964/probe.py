import asyncio, importlib.util, sys, wave
MODE = sys.argv[1]
try:
    from livekit import agents, rtc
except Exception as e:
    print(f"{MODE}: import livekit.agents FAILED: {type(e).__name__}: {e}")
    sys.exit(0)
import livekit.local_inference as li
print(f"{MODE}: import livekit.agents ok; local_inference from {li.__file__.split('w4964/')[-1]}")
print("real package installed:", any("local_inference" in p and "stub" not in p for p in [li.__file__]))
from livekit.agents import Agent, AgentSession
from livekit.agents.vad import VADEventType
from livekit.plugins import silero
from fake_llm import FakeLLM, FakeLLMResponse


async def main():
    llm = FakeLLM(fake_responses=[FakeLLMResponse(input="what is open today", content="Two approvals are open.", ttft=0.01, duration=0.02)])
    try:
        AgentSession(llm=llm)
        print("default AgentSession (no vad=): constructed")
    except Exception as e:
        print(f"default AgentSession (no vad=): {type(e).__name__}: {e}")
    from livekit.agents import inference
    try:
        inference.VAD().stream()
        print("bundled inference.VAD stream: opened")
    except Exception as e:
        print(f"bundled inference.VAD stream: {type(e).__name__}: {e}")
    vad = silero.VAD.load()
    async with AgentSession(llm=llm, vad=vad, turn_handling={"turn_detection": "vad"}) as s:
        await s.start(Agent(instructions="You are AURORA."))
        r = await s.run(user_input="what is open today")
        print("text turn reply:", [e.item.text_content for e in r.events if e.type == "message" and e.item.role == "assistant"])
    for path in sys.argv[2:]:
        import av
        stream = vad.stream()
        res = av.AudioResampler(format="s16", layout="mono", rate=16000)
        n = 0
        with av.open(path) as c:
            for f in c.decode(audio=0):
                for g in res.resample(f):
                    b = bytes(g.planes[0])[: g.samples * 2]
                    stream.push_frame(rtc.AudioFrame(b, 16000, 1, g.samples)); n += g.samples
        stream.push_frame(rtc.AudioFrame(b"\0\0" * 16000, 16000, 1, 16000))
        stream.end_input()
        ev = [e.type async for e in stream]
        print(f"silero plugin VAD on {path.split('/')[-1]} ({n/16000:.1f}s): start={ev.count(VADEventType.START_OF_SPEECH)} end={ev.count(VADEventType.END_OF_SPEECH)} windows={ev.count(VADEventType.INFERENCE_DONE)}")


asyncio.run(main())
