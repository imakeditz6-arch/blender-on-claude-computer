#!/bin/bash
# run.sh <screen no.> <script.py> <out folder> [start.blend]: plays a script in desktop Blender on a virtual PC screen
export DISPLAY=:$1 LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=${LP:-2} FB=${FBS:-/tmp/fb}$1 OUT=$3; rm -rf "$3"; mkdir -p "$3"
timeout ${T:-110} blender --factory-startup --enable-event-simulate --window-geometry 0 0 1920 1080 ${4:+"$4"} --python "$2" > "$3/log.txt" 2>&1; grep -v "Warning\|^$\|recovery\|quit" "$3/log.txt" | tail -${N:-12}
