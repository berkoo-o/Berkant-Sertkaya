# comp.sh <A|B|C> <bildordner> <ausgabe>  (N0 = erstes Bild: A 0, B 18, C 5): Blender-Bilder + Textebene + Ton → 1080×1920
S=/tmp/claude-0/s/292135342584/scratchpad/kz; R=/home/user/Berkant-Sertkaya/kennzeichen
ffmpeg -v error -y -framerate 30 -start_number ${N0:-0} -i $S/$2/f%04d.png -framerate 30 -i $S/o$1/o%04d.png -i $R/mix_stiltest_$1_music.flac -filter_complex "[0]scale=1080:1920:flags=lanczos,setsar=1[a];[a][1]overlay=0:0:format=auto,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -preset ${P:-medium} -crf ${Q:-17} -c:a aac -b:a 256k -movflags +faststart -shortest $3
