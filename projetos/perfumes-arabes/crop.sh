S=$1
convert source/yara.webp -crop 380x260+310+60 -level 60%,100% +repage -resize 760x $S/a.png
convert source/yara.webp -crop 380x260+310+390 -level 60%,100% +repage -resize 760x $S/b.png
convert source/yara.webp -crop 380x260+310+740 -level 60%,100% +repage -resize 760x $S/c.png
convert source/hawas-black.jpg -crop 540x370+230+30 -level 60%,100% +repage -resize 760x $S/d.png
convert source/hawas-black.jpg -crop 540x370+230+640 -level 60%,100% +repage -resize 760x $S/e.png
convert source/cdn-intense.jpg -level 60%,100% -resize 760x $S/f.png
convert $S/f.png -crop 760x520+0+780 +repage $S/f.png
montage $S/{a,b,c,d,e,f}.png -tile 3x -geometry +6+6 -background '#00f' $S/edges.png
