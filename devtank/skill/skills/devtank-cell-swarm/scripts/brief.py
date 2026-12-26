#!/usr/bin/env python3
"""Decision brief video: a short narrated explainer made from one small JSON file.

Usage: python3 brief.py <brief.json> [--out brief.mp4] [--silent] [--stills-only]

Made for the moment the user must understand a case and decide: about one to three minutes, 1280 x 720,
one still picture per spoken sentence (each new line appears when it is said), captions on every picture.
Cheap by design: no subagents, no browser, no animation engine. Pictures are drawn with Pillow, the voice is
the offline Kokoro model (downloaded once to ~/.cache/thinktank-tts, about 330 MB), the film is joined by ffmpeg.
Typical cost: under two minutes of machine time and a file of a few megabytes.

brief.json:
{
  "title": "Water Programming: where we stand and what you can choose",
  "sub": "A four-minute brief",                      (optional)
  "voice": 16, "speed": 0.92,                          (optional: Kokoro speaker number and speed)
  "scenes": [
    {"head": "What you asked", "kind": "points", "beats": [
        {"show": "Can water be programmed?", "say": "You asked whether water can be programmed.", "tone": "plain"} ]},
    {"head": "The seven stages", "kind": "steps", "beats": [
        {"show": "1 Known facts", "status": "passed", "say": "Stage one passed."} ]},
    {"head": "Three directions", "kind": "table", "cols": ["Direction", "Impact", "Science", "Market"], "beats": [
        {"cells": ["A. Treated water", "Medium", "Yes", "Yes"], "say": "Direction A ..."} ]},
    {"head": "Your choices", "kind": "options", "beats": [
        {"label": "A", "show": "Finish as planned", "sub": "About 5 hours", "say": "Option A ..."} ]}
  ]
}
kinds: points (default), steps, table, options. tone: plain, good, bad, warn. status: passed, failed, skipped, open.
Limits (checked): show up to 70 characters, sub up to 80, a cell up to 28, at most 6 beats in a scene
(7 for steps), say one sentence of up to 30 words. Text that does not fit is reported, not cut.
"""
import json
import os
import shutil
import subprocess
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 30
BG, INK, GREY, LINE = (247, 247, 245), (24, 26, 30), (120, 124, 130), (222, 222, 218)
TONE = {"plain": (52, 98, 200), "good": (30, 140, 84), "bad": (198, 54, 54), "warn": (200, 130, 20)}
STATUS = {"passed": TONE["good"], "failed": TONE["bad"], "skipped": GREY, "open": TONE["warn"]}
FONT_DIRS = ["/usr/share/fonts/opentype/inter", "/usr/share/fonts/truetype/inter", "/usr/share/fonts/truetype/dejavu"]
TTS_DIR = Path(os.environ.get("THINKTANK_TTS", str(Path.home() / ".cache" / "thinktank-tts"))) / "kokoro-multi-lang-v1_0"
TTS_URL = "https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-multi-lang-v1_0.tar.bz2"
problems = []
# Words the voice model does not know are skipped without a sound. Give their sounds here or under "lexicon" in the
# brief (word: sounds separated by spaces; copy the sounds of a similar word from lexicon-us-en.txt).
EXTRA_WORDS = {
    "zamzam": "z ˈ æ m z æ m", "zamzam's": "z ˈ æ m z æ m z",
    "quran": "k ɔ ɹ ˈ ɑ n", "qur'an": "k ɔ ɹ ˈ ɑ n",
    "recited": "ɹ ə s ˈ I ɾ ᵻ d",
}
skipped = []


def font(weight, size):
    for d in FONT_DIRS:
        for name in ("Inter-%s.otf" % weight, "Inter-%s.ttf" % weight,
                     "DejaVuSans-Bold.ttf" if weight in ("Bold", "SemiBold") else "DejaVuSans.ttf"):
            p = Path(d) / name
            if p.exists():
                return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def wrap(d, text, f, width):
    words, lines, cur = str(text).split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines or [""]


def put(d, xy, text, f, fill, width, max_lines, where, gap=1.25):
    lines = wrap(d, text, f, width)
    if len(lines) > max_lines:
        problems.append("%s: text needs %d lines, %d allowed: %r" % (where, len(lines), max_lines, text))
    x, y = xy
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += int(f.size * gap)
    return y


def frame(brief, si, bi):
    """Picture for scene si with beats 0..bi visible; bi = -1 is the title card."""
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    if si < 0:
        d.rectangle([0, 0, W, 10], fill=TONE["plain"])
        y = put(d, (90, 230), brief["title"], font("Bold", 58), INK, W - 180, 3, "title", 1.15)
        if brief.get("sub"):
            put(d, (90, y + 24), brief["sub"], font("Regular", 30), GREY, W - 180, 2, "sub")
        return im
    sc = brief["scenes"][si]
    beats = sc["beats"]
    kind = sc.get("kind", "points")
    where = "scene %d (%s)" % (si + 1, sc["head"])
    if len(beats) > (7 if kind == "steps" else 6):
        problems.append("%s: %d beats; split the scene" % (where, len(beats)))
    d.rectangle([0, 0, W, 8], fill=TONE["plain"])
    put(d, (70, 44), sc["head"], font("SemiBold", 42), INK, W - 300, 1, where + " head")
    d.text((W - 70, 58), "%d / %d" % (si + 1, len(brief["scenes"])), font=font("Regular", 22), fill=GREY, anchor="ra")
    d.line([70, 112, W - 70, 112], fill=LINE, width=2)
    top, bottom = 140, 590
    if kind == "steps":
        n = len(beats)
        bw = (W - 140 - (n - 1) * 14) // n
        for i, b in enumerate(beats):
            x = 70 + i * (bw + 14)
            on = i <= bi
            col = STATUS.get(b.get("status", "open"), GREY) if on else LINE
            d.rounded_rectangle([x, 200, x + bw, 420], radius=14, fill=(255, 255, 255), outline=col, width=5 if i == bi else 3)
            d.rectangle([x + 3, 203, x + bw - 3, 216], fill=col)
            if on:
                put(d, (x + 14, 236), b["show"], font("SemiBold", 22), INK, bw - 28, 4, where + " step %d" % (i + 1), 1.2)
                d.text((x + bw // 2, 388), b.get("status", "").upper(), font=font("Bold", 18), fill=col, anchor="mm")
        if beats[bi].get("sub"):
            put(d, (70, 470), beats[bi]["sub"], font("Regular", 28), INK, W - 140, 3, where + " sub")
    elif kind == "table":
        cols = sc.get("cols", [])
        n = max(len(cols), max(len(b.get("cells", [])) for b in beats))
        first = int((W - 140) * 0.34)
        cw = [first] + [(W - 140 - first) // (n - 1)] * (n - 1) if n > 1 else [W - 140]
        x0, y = 70, top
        fh, fc = font("SemiBold", 22), font("Regular", 24)
        x = x0
        for i, c in enumerate(cols):
            d.text((x + 8, y), c, font=fh, fill=GREY)
            x += cw[i]
        y += 40
        rh = min(92, (bottom - y) // max(1, len(beats)))
        for i, b in enumerate(beats):
            if i > bi:
                break
            d.line([x0, y, W - 70, y], fill=LINE, width=2)
            if i == bi:
                d.rectangle([x0, y + 2, x0 + 6, y + rh - 4], fill=TONE.get(b.get("tone", "plain")))
            x = x0
            for j, c in enumerate(b.get("cells", [])):
                f = font("SemiBold", 24) if j == 0 else fc
                put(d, (x + 16 if j == 0 else x + 8, y + 12), c, f, INK if i == bi else (70, 72, 78), cw[j] - 24, 2,
                    where + " row %d cell %d" % (i + 1, j + 1), 1.2)
                x += cw[j]
            y += rh
    elif kind == "options":
        ch = min(104, (bottom - top) // max(1, len(beats)) - 10)
        y = top
        for i, b in enumerate(beats):
            if i > bi:
                break
            col = TONE.get(b.get("tone", "plain"))
            d.rounded_rectangle([70, y, W - 70, y + ch], radius=14, fill=(255, 255, 255), outline=col if i == bi else LINE, width=4 if i == bi else 2)
            d.ellipse([92, y + ch // 2 - 28, 148, y + ch // 2 + 28], fill=col)
            d.text((120, y + ch // 2), str(b.get("label", i + 1)), font=font("Bold", 30), fill=(255, 255, 255), anchor="mm")
            tight = ch < 96                      # five or more cards: smaller type so the second line stays inside the card
            put(d, (172, y + (8 if tight else 14)), b["show"], font("SemiBold", 26 if tight else 28), INK, W - 280, 1, where + " option %d" % (i + 1))
            if b.get("sub"):
                put(d, (172, y + (43 if tight else 54)), b["sub"], font("Regular", 20 if tight else 22), (70, 72, 78), W - 280, 1 if tight else 2, where + " option %d sub" % (i + 1), 1.2)
            if ch < 76:
                problems.append("%s: %d option cards do not fit; use at most 5" % (where, len(beats)))
            y += ch + 10
    else:
        y = top
        for i, b in enumerate(beats):
            if i > bi:
                break
            col = TONE.get(b.get("tone", "plain"))
            ink = INK if i == bi else (86, 88, 94)
            if b.get("big"):
                d.text((70, y - 4), str(b["big"]), font=font("Bold", 56), fill=col)
                tw = int(d.textlength(str(b["big"]), font=font("Bold", 56))) + 28
                y2 = put(d, (70 + tw, y + 12), b["show"], font("Medium", 30), ink, W - 140 - tw, 2, where + " beat %d" % (i + 1))
                y = max(y + 76, y2) + 14
            else:
                d.ellipse([74, y + 12, 92, y + 30], fill=col)
                y = put(d, (112, y), b["show"], font("Medium", 32), ink, W - 190, 2, where + " beat %d" % (i + 1)) + 4
                if b.get("sub"):
                    y = put(d, (112, y), b["sub"], font("Regular", 24), GREY, W - 190, 2, where + " beat %d sub" % (i + 1)) + 4
                y += 12
        if y > bottom + 10:
            problems.append("%s: content reaches y %d, below the caption band; use fewer or shorter beats" % (where, y))
    say = beats[bi].get("say", "")
    d.rectangle([0, 610, W, H], fill=(32, 34, 40))
    if say:
        if len(say.split()) > 30:
            problems.append("%s beat %d: sentence has %d words (30 allowed)" % (where, bi + 1, len(say.split())))
        put(d, (70, 628), say, font("Regular", 24), (240, 240, 236), W - 140, 3, where + " caption %d" % (bi + 1), 1.25)
    return im


def get_tts(brief, silent):
    if silent:
        return None
    try:
        import sherpa_onnx
    except Exception as e:
        print("voice library missing (%s): silent brief. Install with: pip install sherpa-onnx" % e)
        return None
    if not (TTS_DIR / "model.onnx").exists():
        print("voice model missing: downloading once to %s (about 330 MB)" % TTS_DIR.parent)
        TTS_DIR.parent.mkdir(parents=True, exist_ok=True)
        r = subprocess.run("cd %s && curl -fL -s -o k.tar.bz2 %s && tar xf k.tar.bz2 && rm k.tar.bz2" % (TTS_DIR.parent, TTS_URL), shell=True)
        if r.returncode != 0 or not (TTS_DIR / "model.onnx").exists():
            print("download failed: silent brief")
            return None
    M = str(TTS_DIR)
    import re
    base = (TTS_DIR / "lexicon-us-en.txt").read_text(encoding="utf-8")
    known = {}
    for ln in base.split("\n"):
        pr = ln.split(None, 1)
        if len(pr) == 2:
            known.setdefault(pr[0].lower(), pr[1].strip())
    extra = dict(EXTRA_WORDS); extra.update({k.lower(): v for k, v in brief.get("lexicon", {}).items()})
    extra = {k: v for k, v in extra.items() if k not in known}
    sib, vless = {"s", "z", "ʃ", "ʒ", "ʧ", "ʤ"}, {"p", "t", "k", "f", "θ"}
    kn = lambda w: known.get(w) or extra.get(w)
    plural = lambda ph: ph + (" ᵻ z" if ph.split()[-1] in sib else " s" if ph.split()[-1] in vless else " z")
    past = lambda ph: ph + (" ᵻ d" if ph.split()[-1] in ("t", "d") else " t" if ph.split()[-1] in vless | {"s", "ʃ", "ʧ"} else " d")

    def derive(w):                                   # plural, possessive, -ed, -ing, two words joined
        if w.endswith("'s") and kn(w[:-2]): return plural(kn(w[:-2]))
        if w.endswith("s'") and kn(w[:-1]): return kn(w[:-1])
        if w.endswith("ies") and kn(w[:-3] + "y"): return plural(kn(w[:-3] + "y"))
        if w.endswith("es") and kn(w[:-2]) and not kn(w[:-1]): return plural(kn(w[:-2]))
        if w.endswith("s") and kn(w[:-1]): return plural(kn(w[:-1]))
        if w.endswith("ed"):
            for b in (w[:-2], w[:-1], w[:-3] if len(w) > 4 and w[-3] == w[-4] else ""):
                if b and kn(b): return past(kn(b))
        if w.endswith("ing"):
            for b in (w[:-3], w[:-3] + "e", w[:-4] if len(w) > 5 and w[-4] == w[-5] else ""):
                if b and kn(b): return kn(b) + " ɪ ŋ"
        for i in range(len(w) - 3, 2, -1):
            if kn(w[:i]) and kn(w[i:]): return kn(w[:i]) + " " + kn(w[i:])
        return None

    words, digits = set(), set()
    for sc in brief["scenes"]:
        for b in sc["beats"]:
            t = b.get("say", "").replace("\u2019", "'")
            words |= {w.lower().strip("'") for w in re.findall(r"[A-Za-z][A-Za-z']*", t)}
            digits |= set(re.findall(r"\S*\d\S*", t))
    missing = []
    for w in sorted(words):
        if w and not kn(w):
            ph = derive(w)
            if ph: extra[w] = ph
            else: missing.append(w)
    if missing:
        problems.append("the voice does not know these words and would skip them: %s. Add their sounds under \"lexicon\" in the brief, or reword." % ", ".join(missing))
    if digits:
        problems.append("numbers written as digits are spoken unreliably; spell them in words in \"say\": %s" % ", ".join(sorted(digits)))
    lex = Path(brief["_work"]) / "lexicon.txt"
    lex.write_text(base.rstrip("\n") + "\n" + "".join("%s %s\n" % kv for kv in extra.items()), encoding="utf-8")
    cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
        model=M + "/model.onnx", voices=M + "/voices.bin", tokens=M + "/tokens.txt", data_dir=M + "/espeak-ng-data",
        dict_dir=M + "/dict", lexicon=str(lex) + "," + M + "/lexicon-zh.txt"), num_threads=2))
    return sherpa_onnx.OfflineTts(cfg)


def speak(tts, text, sid, speed, path):
    """Write one sentence as 16-bit mono wav; return (seconds, sample rate)."""
    import numpy as np
    import re
    import tempfile
    sys.stderr.flush()
    keep = os.dup(2)
    with tempfile.TemporaryFile() as tf:          # the model reports unknown words on the C-level error stream
        os.dup2(tf.fileno(), 2)
        try:
            a = tts.generate(text, sid=sid, speed=speed)
        finally:
            os.dup2(keep, 2); os.close(keep)
        tf.seek(0)
        for w in re.findall(r"OOV word skipped: '([^']*(?:'[a-z]+)?)'", tf.read().decode("utf-8", "replace")):
            skipped.append(w)
    x = np.array(a.samples, dtype=np.float32).reshape(-1)
    sr = int(a.sample_rate)
    idx = np.where(np.abs(x) > 0.012)[0]
    if len(idx):
        x = x[max(0, idx[0] - int(.03 * sr)): idx[-1] + int(.10 * sr)]
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
    return len(x) / sr, sr


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    src = Path(args[0])
    brief = json.loads(src.read_text(encoding="utf-8"))
    out = Path(args[args.index("--out") + 1]) if "--out" in args else src.with_suffix(".mp4")
    work = src.parent / (src.stem + "_work")
    shutil.rmtree(work, ignore_errors=True)
    (work / "png").mkdir(parents=True)
    brief["_work"] = str(work)
    # 1. pictures
    shots = [(-1, -1, None)]
    for si, sc in enumerate(brief["scenes"]):
        for bi, b in enumerate(sc["beats"]):
            shots.append((si, bi, b.get("say", "")))
    for k, (si, bi, _) in enumerate(shots):
        frame(brief, si, bi).save(work / "png" / ("%03d.png" % k))
    if problems:
        print("LAYOUT PROBLEMS (%d): fix the text, then run again" % len(problems))
        for p in problems:
            print("  - " + p)
    print("pictures: %d in %s" % (len(shots), work / "png"))
    if "--stills-only" in args:
        return 1 if problems else 0
    # 2. voice and timings
    tts = get_tts(brief, "--silent" in args)
    sid, speed = int(brief.get("voice", 16)), float(brief.get("speed", 0.92))
    durs, wavs, sr = [], [], 24000
    for k, (si, bi, say) in enumerate(shots):
        if si < 0:
            durs.append(2.6); wavs.append(None); continue
        if tts and say:
            p = work / ("v%03d.wav" % k)
            sec, sr = speak(tts, say, sid, speed, p)
            wavs.append(p)
            last = bi == len(brief["scenes"][si]["beats"]) - 1
            durs.append(round(sec + (0.9 if last else 0.45), 2))
        else:
            wavs.append(None)
            durs.append(round(max(2.2, len(say.split()) * 0.42 + 0.8), 2))
    durs[-1] += 1.5
    # 3. one encoded file per scene (title card is its own file), joined without re-encoding
    enc = ["-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS)]
    groups = {}
    for k, (si, bi, _) in enumerate(shots):
        groups.setdefault(si, []).append(k)
    files = []
    for si in sorted(groups):
        lst = work / ("s%02d.txt" % (si + 1))
        with open(lst, "w") as fh:
            for k in groups[si]:
                fh.write("file 'png/%03d.png'\nduration %.2f\n" % (k, durs[k]))
            fh.write("file 'png/%03d.png'\n" % groups[si][-1])
        tmp, fin = work / ("s%02d.tmp.mp4" % (si + 1)), work / ("s%02d.mp4" % (si + 1))
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst.name,
                            "-vf", "fps=%d,format=yuv420p" % FPS, "-t", "%.2f" % sum(durs[k] for k in groups[si])] + enc + [tmp.name], cwd=work)
        if r.returncode != 0:
            print("ffmpeg failed on scene", si + 1)
            return 1
        tmp.rename(fin)
        files.append(fin.name)
    (work / "join.txt").write_text("".join("file '%s'\n" % f for f in files))
    video = work / "video.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "join.txt", "-c", "copy", video.name], cwd=work, check=True)
    total = sum(durs)
    # 4. sound: each sentence placed at the start of its picture
    if tts:
        import numpy as np
        track = np.zeros(int((total + 0.5) * sr), dtype=np.int16)
        t = 0.0
        for k, p in enumerate(wavs):
            if p:
                with wave.open(str(p), "rb") as w:
                    x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
                s = int((t + 0.15) * sr)
                track[s:s + len(x)] = x[:len(track) - s]
            t += durs[k]
        with wave.open(str(work / "voice.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(track.tobytes())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video.name, "-i", "voice.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "96k", "-af", "loudnorm=I=-16:TP=-1.5", "-shortest", "out.tmp.mp4"], cwd=work, check=True)
        (work / "out.tmp.mp4").rename(out)
    else:
        shutil.copy(video, out)
    if skipped:
        problems.append("the voice skipped these words (they are silent in the film): %s. Add their sounds under \"lexicon\" in the brief and run again." % ", ".join(sorted(set(skipped))))
        print("VOICE PROBLEM: " + problems[-1])
    mb = out.stat().st_size / 1e6
    print("BRIEF READY: %s  %.0f s, %.1f MB, %s, %d pictures" % (out, total, mb, "narrated" if tts else "silent with captions", len(shots)))
    print("Look at three pictures in %s before sending. The voice was not listened to: say so." % (work / "png"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
