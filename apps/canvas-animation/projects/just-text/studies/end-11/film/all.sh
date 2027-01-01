#!/bin/zsh
# The whole film in parts, so that a change only costs its own part: zsh all.sh FOLDER [PART ...]      TALL=2160 in front for 4K, JOBS for how many pictures at once
# Then: zsh join.sh THE-END.mp4 0 FOLDER/*.mp4
cd ${0:h}; d=$1; shift; mkdir -p $d
typeset -A P; P=(a "-.929 48" b "48 88" c "88 128" d "128 150" e "150 170" f "170 182" g "182 212.4")
parts=(a b c d e f g); (( $# )) && parts=($@)
for k in $parts; do uv run -q --script render.py film $d/$k.mp4 ${=P[$k]} || exit 1; done
