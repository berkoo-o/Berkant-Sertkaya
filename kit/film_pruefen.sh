#!/bin/bash
# Endkontrolle eines fertigen Videos (rund eine Minute): bash kit/film_pruefen.sh <video.mp4> <arbeitsordner>
# Zeigt Länge, Bilder und Lautheit, sucht Lichtaussetzer (kit/bildpruefung.py) und legt Kontaktbögen (bogen_XX.jpg, alle 0,3 s ein Bild)
# sowie naht.jpg an: die ersten zwei und die letzten drei Bilder nebeneinander, damit man den Loop beurteilen kann.
V=$1; A=$2; K=$(cd "$(dirname "$0")" && pwd); PY=${PYTHON:-python3}; [ -f "$V" ] && [ -n "$A" ] || { echo "Aufruf: bash kit/film_pruefen.sh <video.mp4> <arbeitsordner>"; exit 1; }
mkdir -p "$A"; N=$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "$V" | tr -dc 0-9)
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration,bit_rate -of default=nw=1 "$V" | tr '\n' ' '; echo
(ffmpeg -hide_banner -nostats -i "$V" -af ebur128=peak=true -f null - 2>&1 | grep -E 'I:|Peak:' | tail -2 | tr -s ' ' | tr '\n' ' '; echo) &
$PY "$K/bildpruefung.py" "$V" &
ffmpeg -v error -y -i "$V" -vf "fps=10/3,scale=216:-1,tile=9x4:padding=2" -q:v 3 "$A/bogen_%02d.jpg" &
ffmpeg -v error -y -i "$V" -vf "select='eq(n,0)+eq(n,1)+gte(n,$((N - 3)))',scale=432:-1,tile=5x1" -frames:v 1 -q:v 2 "$A/naht.jpg" &
wait; ls "$A" | tr '\n' ' '; echo
