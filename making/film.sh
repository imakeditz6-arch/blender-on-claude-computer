#!/bin/bash
# film.sh <recordings> <work folder>: 540 pictures + sound -> making_film.mp4
set -e; S=$1; W=$2; cd "$(dirname "$0")"; PY=${PY:-/opt/blender53/venv/bin/python}; rm -rf "$W/out"; mkdir -p "$W/out"
$PY cut.py $S $W/out 0 135 & $PY cut.py $S $W/out 135 270 & $PY cut.py $S $W/out 270 405 & $PY cut.py $S $W/out 405 540 & wait
$PY sound.py $S/edl.json $W/mix.wav
ffmpeg -y -v error -framerate 30 -i $W/out/%04d.png -i $W/mix.wav -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf "scale=out_color_matrix=bt709:out_range=tv" -af volume=-1.4dB -c:a aac -b:a 256k -t 18 -movflags +faststart making_film.mp4
ls -la making_film.mp4
