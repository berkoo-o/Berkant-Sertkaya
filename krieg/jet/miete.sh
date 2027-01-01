#!/bin/bash
# Kriegs-Video, Korrektur „Jet fährt neben den Leitplanken“: rendert auf einem gemieteten Rechner nur die geänderten Ausschnitte (220 Bilder, S1 5–121 und S2 223–325).
# Vorher: mietrechner.sh einrichten krieg. Danach liegt ausschnitte.tar unter dem geheimen Pfad (Port 8000) zum Abholen bereit; nichts wird nachgeladen, der Ablauf läuft genau einmal.
set -u; BASIS=${BASIS:-/workspace/function}; PY=$BASIS/blender/bin/python; J=$BASIS/projekt/krieg/jet; Z=$BASIS/jet; mkdir -p "$Z"; cd "$BASIS/projekt/krieg/blender" || exit 1
export FUNCTION_GPU=$(cat "$BASIS/gpu") FUNCTION_NUR_GPU=1 FUNCTION_OIDN_GPU=1 FPS=50 KASTEN=$J/kaesten.json FAEDEN=${FAEDEN:-4} PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
da() { find "$Z" -name 'f*.png' -size +5k | wc -l; }; t0=$(date +%s)
for v in 1 2 3; do
  "$PY" "$J/run_k.py" S1 anim 1080 32 "$Z" 5 64 > "$BASIS/jet_a.log" 2>&1 & "$PY" "$J/run_k.py" S1 anim 1080 32 "$Z" 64 122 > "$BASIS/jet_b.log" 2>&1 & "$PY" "$J/run_k.py" S2 anim 1080 32 "$Z" 223 326 > "$BASIS/jet_c.log" 2>&1 & wait
  echo "Durchlauf $v: $(da) von 220 Bildern, $(( $(date +%s) - t0 )) s"; [ "$(da)" = 220 ] && break
done
G=$BASIS/www/$(cat "$BASIS/pfad"); mkdir -p "$G"; tar -cf "$G/ausschnitte.tmp" -C "$Z" . && mv "$G/ausschnitte.tmp" "$G/ausschnitte.tar"; (cd "$G" && sha256sum ausschnitte.tar > ausschnitte.txt); tail -qn 2 "$BASIS"/jet_?.log
[ "$(da)" = 220 ] && echo "JET FERTIG in $(( ($(date +%s) - t0) / 60 )) min" || echo 'JET UNVOLLSTÄNDIG'
