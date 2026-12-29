#!/bin/bash
# whole.sh <recordings> <pictures of the 18 s video> <work folder>: puts the full making-of together (recordings: tun pth pag vse, edl.json from cut.py)
cd "$(dirname "$0")"; PY=${PY:-/opt/blender53/venv/bin/python}; S=$1; W=$3; JB=../japan/build; mkdir -p "$W"
for j in 0 1 2 3; do $PY whole.py "$S" "$W" $j 4 "$S/edl.json" & done; wait
for f in "$2"/*.png; do ln -sf "$(realpath "$f")" "$W/$(basename "$f")"; done
ONLY=list $PY whole.py "$S" "$W" 0 1 "$S/edl.json"
END=$($PY -c "import json;print(json.load(open('$S/whole.json'))['end'])"); [ "$(ls "$W"/*.png | wc -l)" = "$END" ] || { echo "pictures missing: $(ls "$W"/*.png | wc -l) of $END"; exit 1; }
$PY whole_sound.py "$S/whole.json" $JB/mix.wav "$W/mix.wav" || exit 1
ffmpeg -y -loglevel error -framerate 30 -i "$W/%04d.png" -i $JB/japan_master.mp4 -i "$W/mix.wav" -filter_complex "[0:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,settb=1/30[a];[1:v]trim=start_frame=16,setpts=PTS-STARTPTS,format=yuv420p,setsar=1,fps=30,settb=1/30[b];[a][b]concat=n=2:v=1[v]" -map "[v]" -map 2:a -c:v libx264 -preset medium -crf ${CRF:-22.5} -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af volume=-0.9dB -c:a aac -b:a 256k -shortest -movflags +faststart making_full.mp4
ls -la making_full.mp4
