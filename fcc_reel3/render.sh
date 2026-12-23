#!/bin/bash
# render.sh python A A_mid B C outdir : four parallel parts, then a lossless join
i=0; for r in "0 200" "200 410" "410 640" "640 930"; do "$1" montage.py "$2" "$3" "$4" "$5" "$6/p$i.mkv" $r & i=$((i+1)); done; wait
for k in 0 1 2 3; do echo "file '$6/p$k.mkv'"; done > "$6/l.txt"; ffmpeg -v error -y -f concat -safe 0 -i "$6/l.txt" -c copy "$6/bg.mkv"
