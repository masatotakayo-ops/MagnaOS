# sound.py: voice takes at their times + a calm pad-only bed (no pulse, no plucks) -> soundtrack.wav. A silent film gets the bed alone.
import json, numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly, butter, sosfilt
W = json.load(open('words.json')); SR = 48000; TOTAL = W['voice_end'] + 3.6; N = int(TOTAL * SR); v = np.zeros(N, np.float32)
for g in W['groups']:
    sr, x = wavfile.read(g['file']); x = resample_poly(x.astype(np.float32) / 32768, SR, sr); a = int(g['t0'] * SR); v[a:a + len(x)] += x[:N - a]
if W['groups']:
    v = sosfilt(butter(2, 70, 'hp', fs=SR, output='sos'), v)
    env = np.sqrt(np.convolve(v ** 2, np.ones(480) / 480, 'same')) + 1e-9; over = np.maximum(20 * np.log10(env) + 20, 0); v = v * 10 ** (-(over * (1 - 1 / 2.5)) / 20)   # light compression
    v = v / np.sqrt((v[np.abs(v) > 0.01] ** 2).mean()) * 0.14                                                                                                      # level by loudness, not by peak
t = np.arange(N) / SR; pad = np.zeros(N, np.float32); L = 9.0
chords = [[146.83, 220.0, 293.66, 369.99, 440.0], [123.47, 185.0, 293.66, 369.99, 440.0], [98.0, 196.0, 293.66, 392.0, 493.88], [110.0, 220.0, 277.18, 329.63, 440.0]]
for k in range(int(TOTAL / L) + 2):
    t0 = k * L - 1.5; e = np.clip((t - t0) / 3.0, 0, 1) * np.clip((t0 + L + 3.0 - t) / 3.0, 0, 1); e = np.sin(e * np.pi / 2) ** 2
    if e.max() <= 0: continue
    for f in chords[k % 4]:
        for d in (-0.35, 0.3): pad += (e * np.sin(2 * np.pi * (f + d) * t + k + d) * (0.5 if f > 300 else 1.0)).astype(np.float32)
pad = sosfilt(butter(2, 1400, 'lp', fs=SR, output='sos'), pad); pad = pad / np.abs(pad).max(); fade = np.clip(t / 2.0, 0, 1) * np.clip((TOTAL - t) / 3.0, 0, 1)
mix = np.tanh(v + pad * (0.03 if W['groups'] else 0.12) * fade)
wavfile.write('soundtrack_raw.wav', SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16)); print('soundtrack %.1f s, %s' % (TOTAL, 'voice and bed' if W['groups'] else 'bed only'))
