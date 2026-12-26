# check_audio.py <film.mp4>: speech recognition of the finished soundtrack against the script. Audio is checked by measurement only; nobody has listened to it.
import json, re, sys, subprocess, numpy as np, difflib, sherpa_onnx
from scipy.io import wavfile
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', sys.argv[1], '-vn', '-ac', '1', '-ar', '16000', 'final16.wav'], check=True)
Wd = "tts/sherpa-onnx-whisper-base.en"; rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f"{Wd}/base.en-encoder.onnx", decoder=f"{Wd}/base.en-decoder.onnx", tokens=f"{Wd}/base.en-tokens.txt", num_threads=2)
sr, x = wavfile.read('final16.wav'); x = x.astype(np.float32) / 32768; segs = json.load(open('words.json'))['segs']; norm = lambda s: re.sub(r"[^a-z' ]", " ", s.lower()).split(); tot = miss = i = 0
while i < len(segs):
    j = i
    while j + 1 < len(segs) and segs[j + 1]['t1'] - segs[i]['t0'] < 24: j += 1
    st = rec.create_stream(); st.accept_waveform(sr, x[int(max(0, segs[i]['t0'] - 0.25) * sr):int((segs[j]['t1'] + 0.35) * sr)]); rec.decode_stream(st)
    A = norm(' '.join(s['text'] for s in segs[i:j + 1])); B = norm(st.result.text); same = sum(b.size for b in difflib.SequenceMatcher(None, A, B).get_matching_blocks()); tot += len(A); miss += len(A) - same; i = j + 1
print('SPEECH CHECK: %d script words, %d not matched (%.1f%%). Numbers heard as digits count as not matched; above about 15%% look for a misread sentence.' % (tot, miss, 100 * miss / tot))
