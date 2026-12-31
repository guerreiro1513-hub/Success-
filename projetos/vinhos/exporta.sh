#!/bin/bash
# uso: exporta.sh <pasta de quadros PNG> <saida.mp4> [audio.wav]   (sem audio = versao muda)
V='scale=out_color_matrix=bt709:out_range=tv,format=yuv420p'; C="-c:v libx264 -preset slow -crf 15 -profile:v high -maxrate 24M -bufsize 34M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart"
if [ -n "$3" ]; then ffmpeg -y -loglevel error -framerate 30 -i "$1/%04d.png" -i "$3" -vf "$V" -af "volume=2.5dB,alimiter=limit=0.84:level=0" $C -c:a aac -b:a 256k -ar 48000 -shortest "$2"
else ffmpeg -y -loglevel error -framerate 30 -i "$1/%04d.png" -vf "$V" $C -an "$2"; fi
