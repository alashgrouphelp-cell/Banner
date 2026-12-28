#!/bin/sh
# Clean up the speaker's voice and keep the picture bit-for-bit (video stream is copied).
# usage: voice_fix.sh in.mp4 out.mp4
# chain: rumble cut, light noise reduction, less boominess, more presence/clarity,
# gentle de-essing, compression for even level, loudness to Instagram level (-14 LUFS).
ffmpeg -v error -y -i "$1" -map 0:v -map 0:a -c:v copy \
  -af "highpass=f=85,afftdn=nr=10:nf=-40:tn=1,equalizer=f=220:t=q:w=1.2:g=-3,equalizer=f=3200:t=q:w=1.4:g=3.5,equalizer=f=8000:t=h:w=1:g=1.5,deesser=i=0.3,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000" \
  -c:a aac -b:a 256k -movflags +faststart "$2"
