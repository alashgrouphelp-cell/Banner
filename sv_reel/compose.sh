#!/bin/bash
# compose.sh bg.mkv overlay_dir out.mp4
ffmpeg -v error -y -i "$1" -framerate 30 -i "$2/o%03d.png" -filter_complex "[1]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[o];[0][o]overlay=eof_action=repeat,format=yuv420p" -frames:v 748 -c:v libx264 -preset medium -crf 16 -maxrate 25M -bufsize 50M -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart "$3"
