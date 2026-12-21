# comp.sh <A|B|C> <bildordner> <ausgabe> : Blender-Bilder + Textebene + Ton → 1080×1920
R="$(cd "$(dirname "$0")" && pwd)"; S=${S:-$R/blender}
ffmpeg -v error -y -framerate 30 -i $S/$2/f%04d.png -framerate 30 -i $S/o$1/o%04d.png -i $R/mix_stiltest_$1_music.flac -filter_complex "[0]scale=1080:1920:flags=lanczos,setsar=1[a];[a][1]overlay=0:0:format=auto,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -preset ${P:-medium} -crf ${Q:-17} -c:a aac -b:a 256k -movflags +faststart -shortest $3
