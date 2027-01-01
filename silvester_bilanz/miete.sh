#!/bin/bash
# Rendert das Silvester-Video einmal auf einem gemieteten Rechner und legt es unter dem geheimen Pfad (Port 8000) zum Abholen bereit.
# Aufruf im Container: STAND=<voller Commit> PFAD=<geheimer Pfad> bash miete.sh   (mietrechner.sh liegt daneben)
# Der Rechner bekommt keine Zugangsdaten und holt sich keine weiteren Aufträge.
set -u; export BASIS=/workspace/function STAND PFAD; V=silvester_bilanz; L=$BASIS/protokoll.txt; HIER=$(cd "$(dirname "$0")" && pwd); M="$HIER/mietrechner.sh"
mkdir -p "$BASIS/www/$PFAD"; echo "$PFAD" > "$BASIS/pfad"; : > "$L"
setsid nohup bash "$M" ansehen $V > "$BASIS/ansehen.log" 2>&1 < /dev/null &
(
  bash "$M" einrichten $V || { echo "ABBRUCH beim Einrichten"; exit 1; }
  k=$(nproc); [ -r /sys/fs/cgroup/cpu.max ] && read -r q z < /sys/fs/cgroup/cpu.max && [ "$q" != max ] && k=$((q / z))
  [ "$k" -ge 10 ] && export FUNCTION_PROCS=4; echo "Kerne: $k, Blender nebeneinander: ${FUNCTION_PROCS:-3}"
  bash "$M" rendern $V || { echo "ABBRUCH beim Rendern, zweiter Anlauf"; bash "$M" rendern $V; } && echo "ALLES FERTIG"
) >> "$L" 2>&1
