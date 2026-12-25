#!/bin/bash
# Fertiger Render in der Cloud mit mehreren Browsern nebeneinander (nur wenn der Nutzer ausdrücklich darum bittet, sonst rendert der PC).
# usage: bash kit/final_cloud_par.sh <seite> <arbeitsordner> <bilder>
#   Umgebung: WORKERS=4 Browser (jeder lastet genau einen Prozessorkern aus), TABS=1 Seite je Browser (jede Seite braucht rund 1,6 GB),
#   CH=220 Bilder je Abschnitt, LIMIT=70 Minuten, FPS=60.
#   <seite> OHNE ?fps=… wie bei kit/final_cloud.sh. Jeder Arbeiter holt sich den nächsten freien Abschnitt (Sperre c_<start>.mp4.lock),
#   rendert ihn verlustfrei nach c_<start>.mp4 und bestätigt ihn mit einer .ok-Datei. Nach LIMIT Minuten beginnt kein neuer Abschnitt mehr,
#   damit der Aufruf in ein Zeitfenster von zwei Stunden passt: als Hintergrundaufgabe der Sitzung starten (ein mit nohup abgehängter Prozess
#   überlebt die Pausen des Containers nicht), immer nur EINMAL gleichzeitig, und so oft wiederholen, bis „noch offen: 0“ erscheint.
#   Danach fügt kit/final_cloud.sh mit derselben Abschnittslänge alles zusammen:
#   bash kit/final_cloud.sh <seite> <arbeitsordner> <bilder> <ton.flac> <ausgabe.mp4> 60 220
cd "$(dirname "$0")/.." || exit 1
PAGE=$1; DIR=$2; N=$3; CH=${CH:-220}; FPS=${FPS:-60}; LIMIT=${LIMIT:-70}; WORKERS=${WORKERS:-4}; T0=$(date +%s); mkdir -p "$DIR"
curl -s -o /dev/null http://localhost:8780/ || { node kit/server.mjs >/dev/null 2>&1 & sleep 2; }
for l in "$DIR"/c_*.mp4.lock; do [ -d "$l" ] && rmdir "$l"; done   # Sperren eines abgebrochenen Laufs
worker() { local W=$1 a b f n try
  for ((a = 0; a < N; a += CH)); do
    b=$((a + CH)); [ $b -gt $N ] && b=$N; f="$DIR/c_$(printf %05d $a).mp4"
    [ -f "$f.ok" ] && continue
    [ $(( ($(date +%s) - T0) / 60 )) -ge $LIMIT ] && { echo "W$W: Zeitfenster zu Ende vor Abschnitt $a"; return; }
    mkdir "$f.lock" 2>/dev/null || continue
    for try in 1 2 3; do
      FINAL=1 LOSSLESS=1 FPS=$FPS node kit/preview.mjs "$PAGE" "$f" ${TABS:-1} $a $b 2>&1 | grep -v "GPU stall" >> "$DIR/w$W.log"
      n=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$f" 2>/dev/null)
      if [ "${n:-0}" = "$((b - a))" ]; then touch "$f.ok"; echo "W$W: Abschnitt $a-$b fertig ($(date -u +%H:%M))"; break; fi
      echo "W$W: Abschnitt $a-$b unvollständig (${n:-0} Bilder), Versuch $try"
    done
    rmdir "$f.lock"; [ -f "$f.ok" ] || { echo "W$W: ABBRUCH bei Abschnitt $a-$b"; return 1; }
  done; }
for ((w = 0; w < WORKERS; w++)); do worker $w & sleep 5; done; wait
left=0; for ((a = 0; a < N; a += CH)); do [ -f "$DIR/c_$(printf %05d $a).mp4.ok" ] || left=$((left + 1)); done
echo "noch offen: $left Abschnitte ($(date -u +%H:%M))"
