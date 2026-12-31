#!/bin/bash
# bash hikaye/yap.sh <id> : ses, kareler, kapak ve video (yaklaşık 10 dakika). Yarıda kalırsa aynı komut sürer.
set -e; cd "$(dirname "$0")"; ID=$1; M=metin/$ID.json; IS=../is/$ID; PY=${PY:-$HOME/.amca/ses/bin/python}; mkdir -p $IS ../cikti
command -v fluidsynth >/dev/null || (apt-get install -y fluidsynth fluid-soundfont-gm >/dev/null 2>&1); $PY -c 'import mido' 2>/dev/null || uv pip install -q --python $PY mido || $PY -m pip install -q mido
ZPY=${ZPY:-$HOME/.amca/zonos/bin/python}; $ZPY soyle.py $M $IS 2>&1 | grep -E "okundu|Error" || true; $PY seslendir.py $M $IS 2>/dev/null | grep -E "okuma|benzerlik|uyarı|TOPLAM"
S=$(md5sum $IS/zaman.json $M ciz.js karakter.js | md5sum); [ "$S" = "$(cat $IS/surum 2>/dev/null)" ] || { rm -rf $IS/kare; echo "$S" > $IS/surum; }
for i in 0 1 2 3; do node ciz.js $IS $M $IS/kare $i 4 & done; wait
node kapak.js $M ../cikti/$ID-kapak.jpg; $PY birlestir.py $M $IS ../cikti/$ID.mp4
ffmpeg -v error -y -i ../cikti/$ID.mp4 -vf "fps=1/2.5,scale=270:-1,tile=8x2" -frames:v 1 $IS/ozet.jpg
