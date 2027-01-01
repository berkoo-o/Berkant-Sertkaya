#!/bin/bash
# Rechnet die direkten Übergänge des Jahresrückblicks einmal auf einem gemieteten Rechner und legt sie unter dem geheimen Pfad (Port 8000) zum Abholen bereit.
# Aufruf im Container: STAND=<voller Commit> PFAD=<geheimer Pfad> bash ue_miete.sh <Ordner mit mietrechner.sh>     Der Rechner bekommt keine Zugangsdaten und holt sich keine weiteren Aufträge.
set -u; export BASIS=/workspace/function; mkdir -p $BASIS/www; echo "$PFAD" > $BASIS/pfad; G=$BASIS/www/$PFAD; mkdir -p "$G"; : > "$G/index.html"; : > $BASIS/www/index.html; L=$BASIS/protokoll.txt; HIER=$(cd "$(dirname "$0")" && pwd)
( while :; do { date -u +%H:%M:%S; tail -c 5000 $L; nvidia-smi --query-gpu=utilization.gpu,memory.used,temperature.gpu --format=csv,noheader 2> /dev/null; free -g | sed -n 2p; uptime; df -h $BASIS | tail -1; } > "$G/stand.tmp" 2>&1; mv -f "$G/stand.tmp" "$G/stand.txt"; cp -u $BASIS/ue/fertig/*.mp4 "$G/" 2> /dev/null; (cd "$G" && ls -l *.mp4 2> /dev/null | awk '{print $5,$9}' > liste.txt); pgrep -f 'http.server 8000' > /dev/null || { P3=$(command -v python3 || ls $BASIS/blender/bin/python 2> /dev/null); [ -n "$P3" ] && (cd $BASIS/www && setsid nohup "$P3" -m http.server 8000 --bind 0.0.0.0 > /dev/null 2>&1 < /dev/null &); }; sleep 4; done ) &
{
  bash "$HIER/mietrechner.sh" einrichten rueckblick2026 || { echo 'EINRICHTEN FEHLGESCHLAGEN'; nvidia-smi; exit 1; }
  NUR_FUNKTIONEN=1; set -- ; source "$HIER/mietrechner.sh"; ORDNER=rueckblick2026; umgebung
  cd $BASIS/projekt/rueckblick2026 && "$PY" ue_rechnen.py $BASIS/ue breite=1080 spp=${SPP:-48} fps=50 procs=${PROCS:-4}
  (cd $BASIS/ue/fertig && sha256sum *.mp4 > "$G/pruefsummen.txt"); echo 'ALLES FERTIG'
} > $L 2>&1
