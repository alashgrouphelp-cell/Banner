#!/bin/bash
# render.sh python clips_dir outdir : four parallel parts, then a lossless join
i=0; for r in "0 130" "130 260" "260 385" "385 510"; do "$1" montage.py "$2" "$3/p$i.mkv" $r & i=$((i+1)); done; wait
for k in 0 1 2 3; do echo "file '$3/p$k.mkv'"; done > "$3/l.txt"; ffmpeg -v error -y -f concat -safe 0 -i "$3/l.txt" -c copy "$3/bg.mkv"
