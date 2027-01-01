#!/bin/bash
# Kontaktbögen aus den Prüfbildern von kit/sample.mjs:  bash kit/kontaktbogen.sh <bilderordner> <ausgabe-präfix>
# Je Bogen 8 × 3 Bilder, beschriftet mit der Stimm-Zeit (Bildnummer / 30 − 0,15 s). Beispiel:
#   node kit/sample.mjs inflation/einkauf.html /tmp/s 0.3 4 && bash kit/kontaktbogen.sh /tmp/s /tmp/cs   → /tmp/cs_00.jpg, /tmp/cs_01.jpg …
# Für ein fertiges Video: Bilder alle 0,3 s mit ffmpeg -vf "fps=10/3,scale=270:480" ziehen und als s_<9·k>.png benennen.
D=$1; O=$2; i=0; n=0; files=($(ls $D/s_*.png | sort))
while [ $i -lt ${#files[@]} ]; do
  args=(); flt=""; k=0
  for f in "${files[@]:$i:24}"; do fr=$(basename $f .png | sed 's/s_0*//'); [ -z "$fr" ] && fr=0; t=$(node -e "console.log(($fr/30-0.15).toFixed(2))")
    args+=(-i $f); flt+="[$k:v]scale=270:480,drawtext=text='$t':x=6:y=6:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.6[v$k];"; k=$((k+1)); done
  ins=""; for j in $(seq 0 $((k-1))); do ins+="[v$j]"; done
  while [ $k -lt 24 ]; do args+=(-f lavfi -i color=c=black:s=270x480); ins+="[$k:v]"; k=$((k+1)); done
  ffmpeg -loglevel error -y "${args[@]}" -filter_complex "${flt}${ins}xstack=inputs=24:grid=8x3" -frames:v 1 -q:v 3 ${O}_$(printf %02d $n).jpg
  i=$((i+24)); n=$((n+1)); done
