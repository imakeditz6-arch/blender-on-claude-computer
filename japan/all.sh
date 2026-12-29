#!/bin/bash
# all.sh: every key picture of the film, one scene at a time (each scene needs most of the memory)
cd "$(dirname "$0")"; P=/opt/blender53/venv/bin/python
for a in "tunnel 3 1920 10" "lake 2 1920 12" "pagoda 5 1600 9" "path 5 1600 8"; do for try in 1 2 3; do $P -u render.py $a 2>&1 | grep --line-buffered -E "^(built|lake|tunnel|path|pagoda) |Error|Memory" >> build/render.log; done; done; echo finished >> build/render.log
