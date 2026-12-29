#!/bin/bash
# finish.sh: as soon as a scene has all its key pictures, make its 30 fps finished frames
cd "$(dirname "$0")"; P=/opt/blender53/venv/bin/python
for a in "tunnel 3 150" "lake 2 166" "pagoda 5 150" "path 5 135"; do set -- $a; until [ -f build/$1/$(printf %04d $3).exr ]; do sleep 20; done; $P -u comp.py $1 $2 0 999 >> build/finish.log 2>&1; done; echo finished >> build/finish.log
