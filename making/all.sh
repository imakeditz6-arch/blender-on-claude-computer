#!/bin/bash
# all.sh <work folder>: records the whole session. bl/mid.blend and bl/gate.blend come from an earlier run of gate.py
S=$1; export FBS=$S/fb STEP=1 T=1500; cd "$(dirname "$0")"; P=$PWD
LP=2 ./run.sh 77 $P/gate.py $S/gA & LP=2 ./run.sh 78 $P/gate.py $S/gB $S/bl/mid.blend &
(LP=2 ./run.sh 79 $P/tree.py $S/tr $S/bl/gate.blend; LP=2 ./run.sh 79 $P/land.py $S/la $S/tr/tree.blend; IMG=$P/../japan/build/out_lake/0060.png LP=2 ./run.sh 79 $P/fin.py $S/fi $S/la/land.blend) & wait; echo ALLDONE
