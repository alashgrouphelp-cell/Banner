#!/bin/bash
# compose.sh background overlay_dir audio_source out.mp4
ffmpeg -v error -y -i "$1" -framerate 30 -i "$2/o%04d.png" -i "$3" -filter_complex "[0:v]fps=30,format=yuv420p[a];[1]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[o];[a][o]overlay=eof_action=repeat,format=yuv420p[v];[2:a]volume=${GAIN:-0.5}dB,alimiter=limit=0.70:level=0,aresample=48000[s]" -map "[v]" -map "[s]" -t 20.2 -c:v libx264 -preset veryfast -crf 16 -maxrate 25M -bufsize 50M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart "$4"
