#!/bin/zsh
# contact.sh OUT.jpg COLS WIDTH FOLDER...: all frames of the folders, one folder after the other
cd $(dirname $0); setopt null_glob; out=$1; c=$2; w=$3; shift 3; f=(); for d in "$@"; do f+=($d/*.exr); done
uv run -q --no-project --with opencv-python-headless --with numpy --with OpenEXR --with pillow python devel.py $out $c $w $f
