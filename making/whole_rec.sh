#!/bin/bash
# whole_rec.sh <work folder>: records the four new sessions. Needs virtual screens 77 to 80 with their picture files in <work folder>/fb77 to fb80,
# and bl/assets.blend made by assets.py. Then run whole.sh
S=$1; export FBS=$S/fb ASSETS=$S/bl/assets.blend STEP=2 T=1500 LP=2; cd "$(dirname "$0")"; P=$PWD; J=$P/../japan/build
IMG=$J/out_tunnel/0036.png ./run.sh 77 $P/tunnel.py $S/tun & IMG=$J/out_path/0045.png ./run.sh 78 $P/path.py $S/pth & IMG=$J/out_pagoda/0042.png ./run.sh 79 $P/pagoda.py $S/pag &
MUS=$J/mix.wav STEP=1 ./run.sh 80 $P/clips.py $S/vse & wait; echo ALLDONE
