#!/bin/zsh
# The pictures between moments, from output-plates into output-between: zsh between.sh NAME DEPTH PICTURE PICTURE ...   (pictures as FOLDER/NUMBER)
cd ${0:h}; n=$1; d=$2; shift 2; f=(); for p in $@; do f+=(output-plates/$p.png); done
uv run -q --script ../../tools/between.py output-between/$n ${SIZE:-1408x792} $d $f
