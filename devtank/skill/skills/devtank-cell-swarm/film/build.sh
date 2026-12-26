#!/bin/bash
# build.sh <setup|voice|stills|render>   Run from anywhere; it works inside its own folder (RUN/film).
#   setup   install what the film needs (once per machine)
#   voice   record the narration from segs.json, check every sentence, build data.js
#   stills  one full-size still at the busiest moment of every scene, plus stills/sheet.jpg  -> LOOK at them
#   render  render every frame once, add the sound, check the file
# env: SILENT=1 (captions over music, no voice), VOICE, SPEED, PORT
set -e; cd "$(dirname "$0")"; PORT=${PORT:-8765}; export URL=http://localhost:$PORT/film.html
serve(){ python3 -m http.server $PORT >/dev/null 2>&1 & SRV=$!; sleep 1; }
stop(){ kill $SRV 2>/dev/null || true; }
pipi(){ pip install -q "$@" 2>/dev/null || pip install -q --break-system-packages "$@"; }
case "${1:-}" in
setup)
  command -v ffmpeg >/dev/null || { echo "STOP: ffmpeg is not installed"; exit 1; }
  [ -d node_modules/gsap ] && [ -d node_modules/lucide-static ] && [ -d node_modules/@fontsource-variable/inter ] || npm install --silent --no-audit --no-fund gsap lucide-static @fontsource-variable/inter
  python3 -c "import numpy, scipy, playwright" 2>/dev/null || pipi numpy scipy playwright
  python3 -c "from playwright.sync_api import sync_playwright as s; p=s().start(); p.chromium.launch().close(); p.stop()" 2>/dev/null || python3 -m playwright install chromium
  python3 -c "import sherpa_onnx" 2>/dev/null || pipi sherpa-onnx==1.10.46 || echo "NOTE: the voice library could not be installed"
  bash tts_setup.sh || echo "NOTE: the voice model could not be downloaded. The film will be captions over music; say so on delivery."
  echo SETUP_DONE ;;
voice)
  if grep -n "REPLACE" segs.json story.js; then echo "STOP: fill every REPLACE above first."; exit 1; fi
  [ -n "$SILENT" ] || python3 lexcheck.py || { echo "STOP: fix the words above, then run voice again."; exit 1; }
  python3 narrate.py ${SILENT:+--silent} 2>&1 | grep -v -E "resampler|sample_rate|max_num_sentences|^$" || true
  [ -f words.json ] || { echo "STOP: narration failed"; exit 1; }
  node mkdata.mjs ;;
stills)
  node mkdata.mjs >/dev/null; serve; rm -rf stills; python3 peek.py auto stills || { stop; exit 1; }; stop
  n=$(ls stills/*.jpg | wc -l); ffmpeg -y -loglevel error -pattern_type glob -i 'stills/t*.jpg' -vf "scale=640:-1,tile=4x$(( (n + 3) / 4 ))" -frames:v 1 stills/sheet.jpg
  echo "Look at every still in stills/ at full size before rendering: overlaps, text off its card, empty scenes." ;;
render)
  node mkdata.mjs >/dev/null; serve; rm -rf sc
  python3 render.py 0 2 > r0.log 2>&1 & P=$!; python3 render.py 1 2 > r1.log 2>&1 || true; wait $P || true; stop
  if grep -h "rc" r0.log r1.log | grep -v -q "rc 0$" || ! ls sc/c000.mp4 >/dev/null 2>&1; then echo "STOP: a render chunk failed:"; tail -n 5 r0.log r1.log; exit 1; fi
  python3 sound.py
  I=$(ffmpeg -hide_banner -i soundtrack_raw.wav -af loudnorm=print_format=summary -f null - 2>&1 | grep "Input Integrated" | grep -o -E "\-?[0-9.]+" | head -1)
  TGT=-16; python3 -c "import json,sys; sys.exit(0 if json.load(open('words.json')).get('silent') else 1)" && TGT=-26
  G=$(python3 -c "print(round(min(12, max(-12, $TGT - ($I) + 0.6)), 1))")
  ffmpeg -y -loglevel error -i soundtrack_raw.wav -af "volume=${G}dB,alimiter=limit=0.84:attack=5:release=60:level=disabled" -ar 48000 soundtrack.wav
  ls sc/c*.mp4 | sed "s/^/file '/; s/$/'/" > list.txt; ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy sc/video.mp4
  OUT="$(python3 -c "import json;print(json.load(open('facts.json'))['title'])") think tank run - explainer.mp4"
  ffmpeg -y -loglevel error -i sc/video.mp4 -i soundtrack.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 224k -shortest -movflags +faststart tmp_final.mp4 && mv tmp_final.mp4 "$OUT"
  ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,nb_frames -of default=nw=1 "$OUT" | tr '\n' ' '; echo
  ffmpeg -v error -i "$OUT" -f null - && echo DECODE_OK
  ffmpeg -hide_banner -i "$OUT" -vn -af loudnorm=print_format=summary -f null - 2>&1 | grep -E "Input Integrated|Input True Peak"
  ffmpeg -y -loglevel error -i "$OUT" -vf "fps=1/6,scale=480:-1,tile=8x6" -frames:v 1 sheet.jpg
  python3 -c "import json,sys; sys.exit(1 if json.load(open('words.json')).get('silent') else 0)" && python3 check_audio.py "$OUT" 2>/dev/null || echo "SPEECH CHECK skipped (silent film)"
  echo "FILM: $(pwd)/$OUT   Look at sheet.jpg, then attach the MP4." ;;
*) echo "usage: build.sh setup | voice | stills | render"; exit 1 ;;
esac
