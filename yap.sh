#!/usr/bin/env bash
# bash yap.sh <id>: ses, çizim, birleştirme, denetim. Yarıda kalırsa aynı komut kaldığı yerden sürer.
set -euo pipefail
cd "$(dirname "$0")"; O="${AMCA_ORTAM:-$HOME/.amca}"; ID="$1"; J="icerik/$ID.json"; I="is/$ID"; mkdir -p "$I"
[ -f "$I/zaman.json" ] && [ "$I/zaman.json" -nt "$J" ] || { HF_HUB_DISABLE_XET=1 "$O/ses/bin/python" amca/seslendir.py "$J" "$I" > "$I/ses.log" 2>&1; rm -rf "$I/kare"; grep -E 'benzerlik|TOPLAM' "$I/ses.log"; }
"$O/ciz/bin/python" amca/canli.py "$J" "$I" hepsi 720 8 > "$I/ciz.log" 2>&1 || { tail -5 "$I/ciz.log"; exit 1; }
"$O/ses/bin/python" amca/birlestir.py "$J" "$I" "cikti/$ID.mp4"
"$O/ciz/bin/python" amca/canli.py "$J" "$I" kapak 1080 40 "$I/kapak.png" >> "$I/ciz.log" 2>&1
ffmpeg -v error -y -i "$I/kapak.png" -q:v 2 "cikti/$ID.jpg"
ffmpeg -v error -y -i "cikti/$ID.mp4" -vf "fps=1,scale=180:-1,tile=10x4" -frames:v 1 "$I/ozet.jpg"
python3 sistem.py denetle "$ID"
