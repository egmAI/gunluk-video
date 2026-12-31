#!/usr/bin/env bash
# Tecrübe Amca sistemini kurar: çizim (Blender) ve seslendirme (VoxCPM2, Apache-2.0) ayrı ortamlarda durur.
set -euo pipefail
O="${AMCA_ORTAM:-$HOME/.amca}"; mkdir -p "$O"
[ -x "$O/ciz/bin/python" ] || python3.13 -m venv "$O/ciz"
[ -x "$O/ses/bin/python" ] || python3.13 -m venv "$O/ses"
"$O/ciz/bin/pip" install -q bpy==5.3.1 numpy==2.6.0 scipy==1.18.1 scikit-image==0.26.0 pillow==13.0.0 soundfile==0.14.0 & P=$!
"$O/ses/bin/pip" install -q voxcpm==2.0.3 torch==2.16.0 torchaudio==2.11.1 transformers==5.27.1 faster-whisper==1.2.1 numpy==2.5.5 scipy==1.18.1 pillow==13.0.0 soundfile==0.14.0
wait $P
HF_HUB_DISABLE_XET=1 "$O/ses/bin/python" -c "from huggingface_hub import snapshot_download as s; s('openbmb/VoxCPM2', revision='7936080b41163874f38610f46f438e2c0757f9fd')" >/dev/null 2>&1
# hayvan sesleri: ZONOS3-Mini (Apache-2.0) ayrı ortamda
[ -x "$O/zonos/bin/python" ] || python3.13 -m venv "$O/zonos"
"$O/zonos/bin/pip" install -q torch==2.16.0+cpu torchaudio==2.11.1+cpu --index-url https://download.pytorch.org/whl/cpu
"$O/zonos/bin/pip" install -q zyphra-textnorm soundfile librosa accelerate "transformers @ git+https://github.com/huggingface/transformers@bca8e2bce57fcb10b418a54c37b8585d35449c16"
echo hazır
