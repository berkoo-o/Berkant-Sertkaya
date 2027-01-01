#!/bin/bash
# Rendert Three.js-Videos auf einem gemieteten Linux-Rechner mit NVIDIA-Karte (Runpod, Image ubuntu:24.04, als root, NVIDIA_DRIVER_CAPABILITIES=all, Port 8000).
# Das Projekt ist öffentlich, der Rechner braucht keine Zugangsdaten und bekommt auch keine. Jeder Schritt darf beliebig oft laufen, fertige Bilder gelten weiter:
#   bash mietrechner_three.sh alles <ordner> [<ordner> …]        einrichten, Grafik prüfen, alle Proben, alle Videos, bereitstellen
#   bash mietrechner_three.sh einrichten <ordner> [<ordner> …]   Programme, Projekt, Chromium, Prüfung der Grafikkarte
#   bash mietrechner_three.sh probe [<ordner> …]                 je Video 5 Bilder in Endqualität: Zeit je Bild, Hochrechnung, Kontaktbogen
#   bash mietrechner_three.sh rendern [<ordner> …]               ganze Videos; danach liegen sie unter dem geheimen Pfad zum Abholen bereit (Port 8000)
#   bash mietrechner_three.sh stand                              Fortschritt
#   bash mietrechner_three.sh wache <stunden>                    Notbremse: hält den gemieteten Rechner nach dieser Zeit an (wie in mietrechner.sh)
# Umgebung: TABS (Bilder gleichzeitig, sonst nach Kernen und Grafikspeicher), JE_BROWSER (Tabs je Browser, 1), WACHE=<stunden> (Notbremse gleich bei „alles“),
#   ZUSATZ="ordner/src …" (weitere Projektordner, falls eine Seite daraus lädt), dazu CRF, MB, BEHALTEN und die übrigen aus kit/render_three.mjs.
# Vor dem Mieten auf dem PC:  node kit/render_three.mjs pruefen <ordner> [<ordner> …]   (Ist alles auf GitHub?)
set -u
HIER=$(cd "$(dirname "$0")" && pwd); MR=$HIER/mietrechner.sh; L=("${@:2}")
[ -f "$MR" ] || curl -fsSL --retry 5 --connect-timeout 20 -o "$MR" "https://raw.githubusercontent.com/berkoo-o/Berkant-Sertkaya/${ZWEIG:-claude/nice-galileo-neyrpn}/kit/mietrechner.sh" || { echo 'FEHLER: mietrechner.sh lässt sich nicht laden'; exit 1; }
grep -q NUR_FUNKTIONEN "$MR" || { echo 'FEHLER: mietrechner.sh ist zu alt'; exit 1; }
[ "${1:-}" = wache ] && exec bash "$MR" wache "${2:-4}"
NUR_FUNKTIONEN=1; . "$MR"; unset NUR_FUNKTIONEN   # sagt, stirb, versuche, kerne, node_holen, webordner, sperre und die Pfade BASIS, P, W
GEMEINSAM='kit schrift stiltests zeichen/src neuwahl/src'   # daraus laden die Seiten Bausteine
DLL=/usr/lib/x86_64-linux-gnu; EGL_JSON=/usr/share/glvnd/egl_vendor.d/10_nvidia.json

programme_three() {
  if [ -z "${OHNE_APT:-}" ]; then
    versuche apt-get update -qq || return 1
    versuche apt-get install -y -qq --no-install-recommends git curl ca-certificates xz-utils zstd procps python3 ffmpeg libvulkan1 vulkan-tools libglvnd0 libegl1 libgl1 libgles2 libglx0 libopengl0 libx11-6 libxext6 > "$BASIS/apt.log" 2>&1 || { tail -5 "$BASIS/apt.log"; return 1; }
  fi
  ffmpeg -hide_banner -encoders 2> /dev/null | grep -q libx264 || { sagt 'ffmpeg ohne libx264'; return 1; }
}
projekt_three() {   # nur die Ordner dieser Videos und die gemeinsamen Bausteine, ohne Verlauf und ohne fertige Videos
  export GIT_TERMINAL_PROMPT=0; local o g="git -C $P" M=()
  [ -d "$P/.git" ] || { rm -rf "$P"; versuche git clone -q --depth 1 --filter=blob:none --no-checkout -b "$ZWEIG" "$QUELLE" "$P" || return 1; }
  versuche $g fetch -q --depth 1 --filter=blob:none origin "$ZWEIG" || return 1
  for o in "${L[@]}"; do $g cat-file -e "FETCH_HEAD:$o/render.json" 2> /dev/null || { sagt "$o/render.json gibt es im Repository nicht"; return 1; }; done
  { cat "$BASIS/ordner" 2> /dev/null; printf '%s\n' "${L[@]}"; } | sort -u > "$BASIS/ordner.neu"; mv -f "$BASIS/ordner.neu" "$BASIS/ordner"
  while read -r o; do M+=("/$o/"); done < "$BASIS/ordner"; for o in $GEMEINSAM ${ZUSATZ:-}; do M+=("/$o/"); done
  $g config core.sparseCheckout true; $g config core.sparseCheckoutCone false; mkdir -p "$P/.git/info"
  printf '%s\n' '/*' '!/*/' "${M[@]}" '!/*/renders/' '!/*/social/' '!/*/vorschau/' '!/*/voice/' '!/stiltests/bilder/' > "$P/.git/info/sparse-checkout"
  versuche $g reset -q --hard FETCH_HEAD || return 1
  sagt "Projekt: $($g log -1 --format='%h %s' | cut -c1-90)"
}
pakete_three() {
  cd "$P" || return 1
  cmp -s package.json node_modules/.stand || { versuche npm install --no-package-lock --no-audit --no-fund --loglevel=error || return 1; cp package.json node_modules/.stand; }
  if [ -z "${OHNE_APT:-}" ]; then versuche npx playwright install --with-deps --no-shell chromium > "$BASIS/browser.log" 2>&1 || { tail -5 "$BASIS/browser.log"; return 1; }; fi
}
treiber_nachladen() {   # fehlen im Container Zeichen-Bibliotheken des Treibers, kommen genau die der laufenden Treiberfassung dazu
  local v l f N=(libEGL_nvidia libGLX_nvidia libnvidia-eglcore libnvidia-glcore libnvidia-glsi libnvidia-tls libnvidia-glvkspirv) M=()
  v=$(nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -1); [ -n "$v" ] || return 1; [ "${v%%.*}" -ge 550 ] && N+=(libnvidia-gpucomp)
  ldconfig; for f in "${N[@]}"; do ldconfig -p | grep -q "$f\.so\." || M+=("$f"); done; [ ${#M[@]} -eq 0 ] && return 0
  sagt "Im Container fehlen ${M[*]}, lade sie zu Treiber $v"; l=$W/treiber.run
  $CURL -o "$l" "https://us.download.nvidia.com/XFree86/Linux-x86_64/$v/NVIDIA-Linux-x86_64-$v.run" || $CURL -o "$l" "https://us.download.nvidia.com/tesla/$v/NVIDIA-Linux-x86_64-$v.run" || return 1
  rm -rf "$W/treiber"; sh "$l" --extract-only --target "$W/treiber" > "$BASIS/treiber.log" 2>&1 || { tail -3 "$BASIS/treiber.log"; return 1; }
  for f in "${M[@]}"; do cp "$W/treiber/$f.so.$v" "$DLL/" || sagt "$f ist nicht im Treiberpaket"; done
  ldconfig; rm -rf "$W/treiber" "$l"
}
icd() { printf '{"file_format_version": "1.0.1", "ICD": {"library_path": "%s", "api_version": "%s"}}\n' "$1" "$([ "${2:-0}" -ge 570 ] && echo 1.4.303 || echo 1.3.277)"; }
grafik_three() {   # sorgt für Bibliotheken und Beschreibungsdateien und lässt kit/gpu.mjs die Startweise suchen, die wirklich auf der Karte zeichnet
  rm -f "$BASIS/gpu_three"; command -v nvidia-smi > /dev/null || { sagt 'nvidia-smi fehlt, dieser Rechner hat keine NVIDIA-Karte'; return 1; }
  nvidia-smi --query-gpu=name,driver_version,memory.total,utilization.gpu --format=csv,noheader || return 1
  local v i z erste=''; v=$(nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -1 | cut -d. -f1); treiber_nachladen || sagt 'Die Treiber-Bibliotheken ließen sich nicht nachladen, ich versuche es so'
  [ -s "$EGL_JSON" ] || { mkdir -p "${EGL_JSON%/*}"; echo '{"file_format_version": "1.0.0", "ICD": {"library_path": "libEGL_nvidia.so.0"}}' > "$EGL_JSON"; sagt "angelegt: $EGL_JSON"; }
  for i in /etc/vulkan/icd.d/nvidia_icd.json /usr/share/vulkan/icd.d/nvidia_icd.json; do [ -s "$i" ] && { erste=$i; break; }; done
  [ -n "$erste" ] || { erste=/etc/vulkan/icd.d/nvidia_icd.json; mkdir -p "${erste%/*}"; icd libGLX_nvidia.so.0 "$v" > "$erste"; sagt "angelegt: $erste"; }
  icd libEGL_nvidia.so.0 "$v" > "$W/nvidia_icd_egl.json"   # zweiter Versuch: Vulkan über die EGL-Bibliothek, die ohne X11 auskommt
  cd "$P" || return 1; export GPU_LINUX=1 __EGL_VENDOR_LIBRARY_FILENAMES=$EGL_JSON
  for i in "$erste" "$W/nvidia_icd_egl.json"; do
    export VK_DRIVER_FILES=$i VK_ICD_FILENAMES=$i
    if z=$(timeout 900 node kit/gpu.mjs 2> "$BASIS/gpu_three.log"); then
      printf 'export GPU_LINUX=1 GPU_LINUX_ART=%q VK_DRIVER_FILES=%q VK_ICD_FILENAMES=%q __EGL_VENDOR_LIBRARY_FILENAMES=%q\n' "$(sed -n 's/^Startweise: //p' <<< "$z")" "$i" "$i" "$EGL_JSON" > "$BASIS/gpu_three"
      sagt "Chromium zeichnet mit: $(tr '\n' ' ' <<< "$z")"; return 0
    fi
    sagt "mit $i: $(cut -c1-400 "$BASIS/gpu_three.log")"
  done
  sagt 'Zur Fehlersuche:'; vulkaninfo --summary 2>&1 | grep -vE '^$|^=' | tail -25; ls -l /dev/nvidia* /dev/dri 2>&1 | head -20; ldconfig -p | grep -iE 'nvidia' | awk '{print $1}' | sort -u | tr '\n' ' '; echo
  return 1
}

einrichten_three() {
  [ ${#L[@]} -gt 0 ] || stirb 'Ordner fehlt'; echo einrichten > "$BASIS/zustand"; sagt "Richte ein: ${L[*]}"; local a c
  programme_three || stirb 'Systemprogramme'; adresse
  node_holen & a=$!; projekt_three & c=$!; wait $a || stirb 'Node'; wait $c || stirb 'Projekt'
  pakete_three || stirb 'Pakete oder Browser'
  grafik_three || stirb 'Chromium benutzt die NVIDIA-Karte nicht. Diesen Rechner löschen und einen anderen nehmen, auf dem Prozessor würde es Tage dauern'
  echo eingerichtet > "$BASIS/zustand"; sagt 'FERTIG eingerichtet'
}
umgebung_three() { [ -s "$BASIS/gpu_three" ] || stirb 'keine geprüfte Grafikkarte, erst „einrichten“ erfolgreich abschließen'; . "$BASIS/gpu_three"; KERNE=${KERNE:-$(kerne)}; export KERNE PROBE=$BASIS/probe; cd "$P" || exit 1; }
adresse() { local id; webordner; id=${RUNPOD_POD_ID:-$(tr '\0' '\n' < /proc/1/environ 2> /dev/null | sed -n 's/^RUNPOD_POD_ID=//p')}; sagt "Ansehen und abholen: ${id:+https://$id-8000.proxy.runpod.net/$(cat "$BASIS/pfad")/}stand.txt und liste.txt"; }
bereit() {   # fertige Videos eines Ordners in Teilen zu 45 MB, mit Prüfsummen, jedes Mal in einem frischen Ordner
  local A=$P/pc-out/$1 O f; webordner; O=video_$1_$(date -u +%H%M%S); mkdir -p "$G/$O"; : > "$G/$O/index.html"
  for f in "$A"/*.mp4; do [ -f "$f" ] || return 1; split -b 45M -d -a 2 "$f" "$G/$O/$(basename "$f").part" || return 1; done
  (cd "$A" && sha256sum ./*.mp4) > "$G/$O/pruefsummen.txt"; cp "$A"/*.jpg "$G/$O/" 2> /dev/null; ls "$G/$O" > "$G/$O/liste.txt"
  curl -fsS -m 20 -o /dev/null "http://127.0.0.1:8000/$(cat "$BASIS/pfad")/$O/liste.txt" || { pkill -f 'http.server 8000'; sleep 1; webordner; sagt 'Webserver neu gestartet'; }
  sagt "BEREIT: $1, abholen unter $O/liste.txt"
}
stand_three() {
  local o; echo "Zustand: $(cat "$BASIS/zustand" 2> /dev/null) · frei $(df -h "$BASIS" | awk 'END{print $4}') · Karte $(nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader 2> /dev/null | head -1)"
  for o in "${L[@]}"; do cat "$P/pc-out/$o/stand.txt" 2> /dev/null; done; true
}
zeige() {   # Stand, Protokoll, Kontaktbögen und jede Minute das neueste Bild in klein unter den geheimen Pfad (nur lesen)
  local n=0 o f; while :; do
    webordner; { date -u +%H:%M:%S; stand_three; echo; tail -c 8000 "$BASIS/protokoll.txt"; } > "$G/stand.tmp" 2>&1; mv -f "$G/stand.tmp" "$G/stand.txt"; cp -u "$BASIS"/probe/*.jpg "$G/" 2> /dev/null
    if [ $((n % 6)) = 0 ]; then for o in "${L[@]}"; do f=$(ls -t "$P/pc-out/$o"/bilder_*/f*.png 2> /dev/null | sed -n 2p); [ -z "$f" ] || nice ffmpeg -y -v error -i "$f" -vf scale=360:-2 -q:v 4 "$G/bild_$o.jpg" 2> /dev/null; done; fi
    ls "$G" > "$G/liste.txt"; n=$((n + 1)); sleep 10
  done
}

[ ${#L[@]} -gt 0 ] || { [ -f "$BASIS/ordner" ] && mapfile -t L < "$BASIS/ordner"; }; FEHL=()
case "$SCHRITT" in
stand) stand_three; exit 0 ;;
alles|einrichten|probe|rendern) ;;
*) sed -n '2,14p' "$0"; exit 2 ;;
esac
sperre; exec > >(tee -a "$BASIS/protokoll.txt" 9>&-) 2>&1
if [ "$SCHRITT" = alles ] && [ -n "${WACHE:-}" ]; then bash "$MR" wache "$WACHE" 9>&- || sagt 'Die Notbremse ließ sich nicht starten, bitte selbst ans Löschen des Rechners denken'; fi
case "$SCHRITT" in alles|einrichten) einrichten_three ;; esac
[ "$SCHRITT" = einrichten ] && exit 0
[ ${#L[@]} -gt 0 ] || stirb 'Ordner fehlt'; umgebung_three; zeige 9>&- & ZEIGE=$!; trap 'kill $ZEIGE 2> /dev/null' EXIT
if [ "$SCHRITT" != rendern ]; then   # erst alle Proben, damit ein Fehler im letzten Video nicht erst nach Stunden auffällt
  GUT=(); for o in "${L[@]}"; do echo "probe $o" > "$BASIS/zustand"; if node kit/render_three.mjs probe "$o"; then GUT+=("$o"); else FEHL+=("$o"); sagt "Die Probe von $o ist gescheitert, dieses Video wird ausgelassen"; fi; done
  echo geprobt > "$BASIS/zustand"; L=(${GUT[@]+"${GUT[@]}"})
fi
if [ "$SCHRITT" != probe ]; then
  for o in ${L[@]+"${L[@]}"}; do t=$(date +%s); echo "rendern $o" > "$BASIS/zustand"
    if node kit/render_three.mjs rendern "$o" && bereit "$o"; then sagt "FERTIG: $o in $((($(date +%s) - t) / 60)) Minuten"; else FEHL+=("$o"); sagt "$o ist nicht fertig geworden, siehe oben. „rendern $o“ macht dort weiter"; fi; done
fi
if [ ${#FEHL[@]} -gt 0 ]; then echo "fertig mit Fehlern: ${FEHL[*]}" > "$BASIS/zustand"; else echo "fertig: $SCHRITT" > "$BASIS/zustand"; fi
kill $ZEIGE 2> /dev/null; wait $ZEIGE 2> /dev/null; sagt "ENDE: $(cat "$BASIS/zustand"). Alles abholen, danach den Rechner löschen"
webordner; { date -u +%H:%M:%S; stand_three; echo; tail -c 8000 "$BASIS/protokoll.txt"; } > "$G/stand.txt"; rm -f "$G/stand.tmp"; cp -u "$BASIS"/probe/*.jpg "$G/" 2> /dev/null; ls "$G" > "$G/liste.txt"; [ ${#FEHL[@]} -eq 0 ]
