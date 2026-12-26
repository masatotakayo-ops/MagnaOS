#!/bin/bash
# Voice model (Kokoro, offline) and speech-recognition model (Whisper base) for the narration and its check. About 530 MB from GitHub releases.
set -e
mkdir -p tts && cd tts
[ -f kokoro-multi-lang-v1_0/model.onnx ] || { curl -fL -o k.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-multi-lang-v1_0.tar.bz2 && tar xf k.tar.bz2 && rm k.tar.bz2; }
[ -f sherpa-onnx-whisper-base.en/base.en-encoder.onnx ] || { curl -fL -o w.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-base.en.tar.bz2 && tar xf w.tar.bz2 && rm w.tar.bz2; }
echo VOICE_MODELS_OK
