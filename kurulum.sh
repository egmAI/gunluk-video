#!/usr/bin/env bash
# Seslendirme aracını ve Türkçe sesi (fahrettin, CC0 lisanslı) indirir.
set -euo pipefail
cd "$(dirname "$0")"
pip install -q piper-tts numpy
[ -f ses/tr_TR-fahrettin-medium.onnx ] && exit 0
mkdir -p ses
T=$(mktemp -d)
curl -sfL https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-tr_TR-fahrettin-medium.tar.bz2 | tar xj -C "$T"
cp "$T"/*/tr_TR-fahrettin-medium.onnx* ses/
