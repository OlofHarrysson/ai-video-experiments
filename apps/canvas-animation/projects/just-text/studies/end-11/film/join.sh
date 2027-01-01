#!/bin/zsh
# Parts rendered by render.py joined without coding them again, with the song laid under them in one piece: zsh join.sh OUT.mp4 FIRSTFRAME PART.mp4 ...
# Only the pictures of the parts are joined: with the sound of each part in the list the picture would start 21 ms after the song.
set -e; o=${1:a}; f=$2; shift 2; t=$(mktemp -d); for p in $@; do n=$t/${p:t}; ffmpeg -v error -y -i $p -map 0:v -c copy $n; print "file '$n'" >> $t/list; done
ffmpeg -v error -y -f concat -safe 0 -i $t/list -ss $(printf %.5f $((f / 24.))) -i ${0:a:h}/../../end-5/song.wav -map 0:v -map 1:a -c:v copy -af apad -c:a aac -b:a 320k -shortest -movflags +faststart $o; rm -r $t
ffprobe -v error -show_entries stream=codec_type,start_time,nb_frames,duration -of csv=p=0 $o
