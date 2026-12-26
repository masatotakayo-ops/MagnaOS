# narrate.py: segs.json [{id, say, grp}] -> vo/gNN.wav + words.json {segs:[{i,id,t0,t1,text,words:[{w,t0,t1}]}], groups, voice_end, silent}
# Sentences with the same grp are spoken in one take, so they flow. Every sentence is checked by speech recognition.
# env: VOICE (speaker number, default 16 = am_michael, calm American male), SPEED (default 0.9), MAXGAP, GGAP
# `narrate.py --silent`, or a missing voice model, gives estimated timings and no speech: the film is then captions over the music bed.
import json, os, re, sys
import numpy as np
E = os.environ; M = "tts/kokoro-multi-lang-v1_0"; SID = int(E.get("VOICE", "16")); SPEED = float(E.get("SPEED", "0.9")); MAXGAP = float(E.get("MAXGAP", "0.70")); GGAP = float(E.get("GGAP", "0.60"))
S = json.load(open("segs.json")); GRP = []
for i, s in enumerate(S): GRP.append([i]) if not GRP or S[GRP[-1][0]]["grp"] != s["grp"] else GRP[-1].append(i)
wt = lambda w: len(re.sub(r"[^A-Za-z]", "", w)) + 1.6   # rough spoken weight of a word
silent = "--silent" in sys.argv or not os.path.exists(f"{M}/model.onnx")
if not silent:
    try: import sherpa_onnx, difflib; from scipy.io import wavfile
    except Exception as e: print("voice libraries missing (%s): silent timings" % e); silent = True
if silent:
    t = 0.30; segs = []
    for G in GRP:
        for i in G:
            words = S[i]["say"].split(); out = []; t0 = t
            for w in words:
                d = wt(w) * 0.062 / SPEED + (0.28 if w[-1] in ",:;" else 0.0); out.append({"w": w, "t0": round(t, 3), "t1": round(t + d, 3)}); t += d
            segs.append({"i": i, "id": S[i].get("id"), "t0": round(t0, 3), "t1": round(t, 3), "text": S[i]["say"], "words": out}); t += 0.62
        t += GGAP - 0.3
    json.dump({"segs": segs, "groups": [], "voice_end": round(t - GGAP, 3), "silent": True}, open("words.json", "w")); print("SILENT timings, end", round(t - GGAP, 1)); sys.exit(0)
tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=f"{M}/model.onnx", voices=f"{M}/voices.bin", tokens=f"{M}/tokens.txt", data_dir=f"{M}/espeak-ng-data", dict_dir=f"{M}/dict", lexicon=f"{M}/lexicon-us-en.txt,{M}/lexicon-zh.txt"), num_threads=2)))
Wd = "tts/sherpa-onnx-whisper-base.en"; rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f"{Wd}/base.en-encoder.onnx", decoder=f"{Wd}/base.en-decoder.onnx", tokens=f"{Wd}/base.en-tokens.txt", num_threads=2)
norm = lambda s: re.sub(r"[^a-z' ]", " ", s.lower().replace("ise", "ize")).split()
def gaps(x, sr, mn, thr=0.012):                      # silent stretches of at least mn seconds
    w = int(.01 * sr); s = np.array([np.sqrt((x[k:k + w] ** 2).mean()) for k in range(0, len(x) - w, w)]) < thr; g = []; k = 0
    while k < len(s):
        if s[k]:
            j = k
            while j < len(s) and s[j]: j += 1
            if (j - k) * .01 >= mn and k > 0 and j < len(s): g.append((k * .01, j * .01))
            k = j
        else: k += 1
    return g
os.makedirs("vo", exist_ok=True); t = 0.30; segs = []; groups = []; bad = 0
for gi, G in enumerate(GRP):
    a = tts.generate(" ".join(S[i]["say"] for i in G), sid=SID, speed=SPEED); x = np.array(a.samples, dtype=np.float32).reshape(-1); sr = int(a.sample_rate)
    idx = np.where(np.abs(x) > 0.012)[0]; x = x[max(0, idx[0] - int(.02 * sr)): idx[-1] + int(.08 * sr)]
    for g0, g1 in reversed(gaps(x, sr, MAXGAP)):     # cap only very long pauses; the natural ones stay
        cut = (g1 - g0) - MAXGAP; m = (g0 + g1) / 2; x = np.concatenate([x[:int((m - cut / 2) * sr)], x[int((m + cut / 2) * sr):]])
    dur = len(x) / sr; wavfile.write("vo/g%02d.wav" % gi, sr, (np.clip(x, -1, 1) * 32767).astype(np.int16)); groups.append({"file": "vo/g%02d.wav" % gi, "t0": round(t, 3)})
    Gp = gaps(x, sr, 0.14); cum = np.cumsum([0] + [sum(wt(w) for w in S[i]["say"].split()) for i in G]); tot = cum[-1]; B = [0.0]; ends = []; lt = 0.0
    for k in range(1, len(G)):                       # sentence boundaries: the pause nearest the expected place
        exp = lt + (cum[k] - cum[k - 1]) * (dur - lt) / (tot - cum[k - 1]); c = [g for g in Gp if g[1] > lt + 0.5 and abs((g[0] + g[1]) / 2 - exp) < 1.3]
        if c: g = min(c, key=lambda g: abs((g[0] + g[1]) / 2 - exp) - 1.5 * (g[1] - g[0]))
        else: g = (exp - 0.05, exp + 0.05)
        ends.append(g[0]); B.append(g[1]); lt = g[1]
    ends.append(dur)
    for k, i in enumerate(G):
        s0, s1 = B[k], ends[k]; xs = x[int(s0 * sr):int(s1 * sr)]; txt = S[i]["say"]
        st = rec.create_stream(); st.accept_waveform(sr, np.concatenate([np.zeros(sr // 5, np.float32), xs, np.zeros(sr // 2, np.float32)])); rec.decode_stream(st)
        A_, B_ = norm(txt), norm(st.result.text); diff = [(' '.join(A_[i1:i2]), ' '.join(B_[j1:j2])) for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A_, B_).get_opcodes() if tag != 'equal']
        bad += bool(diff); print(S[i].get("id", i), '%.2fs' % (s1 - s0), 'OK' if not diff else diff, flush=True)
        words = txt.split(); Gs = gaps(xs, sr, 0.07); A = [(0, 0.0)]; lw, l2 = 0, 0.0; cw = np.cumsum([0] + [wt(w) for w in words]); d = s1 - s0
        for q, w in enumerate(words[:-1]):           # anchor word times on the pauses after punctuation
            if w[-1] in ',.?!:':
                exp = l2 + (cw[q + 1] - cw[lw]) * (d - l2) / (cw[-1] - cw[lw]); c = [g for g in Gs if g[1] > l2 + 0.2 and abs(g[1] - exp) < 0.7]
                if c: g = min(c, key=lambda g: abs(g[1] - exp) - 0.8 * (g[1] - g[0])); A.append((q + 1, g[1], g[0])); lw, l2 = q + 1, g[1]
        A.append((len(words), d)); out = []
        for n in range(len(A) - 1):
            k0, t0 = A[n][0], A[n][1]; k1 = A[n + 1][0]; t1 = A[n + 1][2] if len(A[n + 1]) > 2 else A[n + 1][1]; span = cw[k1] - cw[k0]
            for q in range(k0, k1): out.append({"w": words[q], "t0": round(float(t + s0 + t0 + (cw[q] - cw[k0]) / span * (t1 - t0)), 3), "t1": round(float(t + s0 + t0 + (cw[q + 1] - cw[k0]) / span * (t1 - t0)), 3)})
        segs.append({"i": i, "id": S[i].get("id"), "t0": round(t + s0, 3), "t1": round(t + s1, 3), "text": txt, "words": out})
    t += dur + GGAP
ve = round(t - GGAP, 3); json.dump({"segs": segs, "groups": groups, "voice_end": ve, "silent": False}, open("words.json", "w"))
print("voice end %.1f s; sentences the check heard differently: %d (numbers heard as digits are harmless; reword a sentence that is misread)" % (ve, bad))
