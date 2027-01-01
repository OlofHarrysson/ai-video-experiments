#!/bin/zsh
# anim.sh PCT SAMPLES SUFFIX scene:frames[:offset] ... : renders scenes one after another (offset: part of a frame between the beat and the first picture)
cd $(dirname $0); pct=$1; smp=$2; suf=$3; shift 3
for a in "$@"; do p=(${(s:|:)a}); /opt/homebrew/bin/blender -b --factory-startup -P room.py -- s_$p[1].py out_$suf/$p[1] $p[2] $pct $smp ${p[3]:-0} 2>&1 | grep --line-buffered "FRAME\|rror" ; done; echo ALLDONE
