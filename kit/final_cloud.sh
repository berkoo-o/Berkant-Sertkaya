#!/bin/bash
# Fertiger Render in der Cloud, in Abschnitten (nur wenn der Nutzer ausdrücklich darum bittet, sonst rendert der PC).
# usage: bash kit/final_cloud.sh <seite> <arbeitsordner> <bilder> <ton.flac> <ausgabe.mp4> [fps=60] [abschnitt=440]
#   <seite> OHNE ?fps=… (kit/preview.mjs rechnet die Bildrate selbst um), zum Beispiel "dexit/video3.html?pr=2"
# Jeder Abschnitt wird verlustfrei gespeichert und mit einer .ok-Datei bestätigt. Nach einem Abbruch denselben Befehl noch einmal
# starten: fertige Abschnitte werden übersprungen. Am Ende werden alle Abschnitte wie in render-pc.mjs kodiert (x264 slow, CRF 14)
# und mit dem Ton (AAC 320 kbit/s) zusammengeführt.
set -u
PAGE=$1; DIR=$2; N=$3; AUDIO=$4; OUT=$5; FPS=${6:-60}; CH=${7:-440}
mkdir -p "$DIR"; : > "$DIR/list.txt"
for ((a = 0; a < N; a += CH)); do
  b=$((a + CH)); [ $b -gt $N ] && b=$N; f="$DIR/c_$(printf %05d $a).mp4"; echo "file '$f'" >> "$DIR/list.txt"
  [ -f "$f.ok" ] && continue
  for try in 1 2 3; do
    FINAL=1 LOSSLESS=1 FPS=$FPS node kit/preview.mjs "$PAGE" "$f" 4 $a $b 2>&1 | grep -v "GPU stall" | tail -1
    n=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$f" 2>/dev/null)
    if [ "${n:-0}" = "$((b - a))" ]; then touch "$f.ok"; echo "Abschnitt $a-$b fertig ($(date -u +%H:%M))"; break; fi
    echo "Abschnitt $a-$b unvollständig (${n:-0} Bilder), Versuch $try"
  done
  [ -f "$f.ok" ] || { echo "ABBRUCH: Abschnitt $a-$b"; exit 1; }
done
ffmpeg -y -loglevel error -f concat -safe 0 -i "$DIR/list.txt" -c:v libx264 -preset slow -crf 14 -profile:v high -level 4.2 -pix_fmt yuv420p -r $FPS "$DIR/video.mp4" || exit 1
ffmpeg -y -loglevel error -i "$DIR/video.mp4" -i "$AUDIO" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -t "$(node -e "console.log(($N / $FPS).toFixed(4))")" -movflags +faststart "$OUT" || exit 1
echo "FERTIG: $OUT ($(date -u +%H:%M))"
