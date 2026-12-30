#!/bin/bash
# uso: exporta.sh <pasta de quadros PNG> <saida.mp4>
D=$(cd "$(dirname "$0")"; pwd)
ffmpeg -y -loglevel error -framerate 30 -i "$1/%04d.png" -i "$D/entrega/trilha-original.wav" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -af "volume=-1.6dB,alimiter=limit=0.84:level=0" -c:v libx264 -preset slow -crf 16 -profile:v high -maxrate 22M -bufsize 30M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart "$2"
