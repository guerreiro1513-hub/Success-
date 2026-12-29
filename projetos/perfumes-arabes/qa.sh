#!/bin/bash
# Fase 6: mede o MP4 final. uso: qa.sh final.mp4 pasta_saida
V=$1; O=$2; mkdir -p $O
ffprobe -v error -show_entries stream=codec_name,profile,width,height,pix_fmt,r_frame_rate,avg_frame_rate,nb_frames,sample_rate,channels:format=duration,size,bit_rate -of compact $V
(ffmpeg -hide_banner -i $V -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2) &
(ffmpeg -v error -y -i $V -c:v libx264 -b:v 2M -maxrate 2.2M -bufsize 4M -preset medium -an $O/wpp2m.mp4 && ffmpeg -v error -y -i $O/wpp2m.mp4 -vf "select='eq(n,240)+eq(n,650)'" -vsync 0 $O/wpp_%d.png) &
(ffmpeg -v error -y -i $V -vf "select='not(mod(n,24))',scale=216:-1,tile=10x3" -frames:v 1 $O/tira.jpg) &
wait
