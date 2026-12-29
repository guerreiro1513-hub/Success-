#!/bin/bash
# junta os quadros: exporta.sh <pasta_quadros>
D=entrega/perfumes-arabes_3D_20261229; V="-c:v libx264 -preset medium -crf 17 -profile:v high -pix_fmt yuv420p -g 30 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart"
ffmpeg -v error -y -framerate 30 -i $1/f_%04d.png -vf "scale=out_color_matrix=bt709:out_range=tv" $V ${D}_SEM-MUSICA.mp4 &&
ffmpeg -v error -y -i ${D}_SEM-MUSICA.mp4 -i composition/assets/musica-sync.wav -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart ${D}_COM-MUSICA.mp4
