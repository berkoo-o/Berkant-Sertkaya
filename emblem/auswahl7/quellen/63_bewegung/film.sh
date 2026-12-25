#!/bin/bash
# film.sh <ordner der raum-bilder> <aus.mp4> <breite>: Raumbilder 1-158, weich in die flache Grafik, danach Blick, Blinzeln, Zuklappen
R=$1; A=$2; B=$3
[ -f flach_raum.mp4 ] || node flach.mjs flach_raum.mp4 '#E01E2B' '#F6EFE2' raum
ffmpeg -v error -y -framerate 50 -start_number 1 -i $R/%04d.png -i flach_raum.mp4 -filter_complex "[0]scale=$B:$B:flags=lanczos,format=gbrp,settb=1/50,setpts=N[a];[1]scale=$B:$B:in_color_matrix=bt709:flags=lanczos,format=gbrp,settb=1/50,setpts=N[b];[a][b]xfade=transition=fade:duration=0.16:offset=3.0,scale=out_color_matrix=bt709,format=yuv420p" -c:v libx264 -preset slow -crf 13 -r 50 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart $A
