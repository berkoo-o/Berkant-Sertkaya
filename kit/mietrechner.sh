#!/bin/bash
# Rendert ein Blender-Video auf einem gemieteten Linux-Rechner mit NVIDIA-Grafikkarte (Runpod oder ähnlich, Ubuntu 22.04/24.04, als root).
# Das Projekt ist öffentlich, der Rechner braucht deshalb keine Zugangsdaten und bekommt auch keine. Ablauf (jeder Schritt darf beliebig oft laufen):
#   bash mietrechner.sh einrichten <ordner>          Programme, Blender, Projekt, Test der Grafikkarte (rund 5 bis 8 Minuten)
#   bash mietrechner.sh probe <ordner>               je Abschnitt zwei Bilder in voller Größe → Zeit je Bild, Gesamtdauer, Kontaktbogen
#   bash mietrechner.sh klein <ordner>               ganzes Video klein und grob mit Text und Ton, zum Prüfen vor dem großen Durchlauf
#   bash mietrechner.sh teil <ordner> <S1,U,…>       nur die Bilder dieser Szenen in Endqualität; "rendern" übernimmt sie später
#   bash mietrechner.sh rendern <ordner>             ganzes Video; danach liegt es unter dem geheimen Pfad zum Abholen bereit (Port 8000)
#   bash mietrechner.sh stand <ordner>               Fortschritt in einer Zeile
#   bash mietrechner.sh ansehen <ordner>             zeigt Stand und Protokoll laufend unter dem geheimen Pfad (nur lesen)
#   bash mietrechner.sh wache <stunden>              Notbremse: hält den gemieteten Rechner (Runpod) nach dieser Zeit an, falls sich niemand mehr meldet
# Der Rechner braucht einen NVIDIA-Treiber ab 580 (bei Runpod: mindestens CUDA 13.0 verlangen) und die Umgebungsvariable NVIDIA_DRIVER_CAPABILITIES=all.
# Größe und Abtastungen stehen in <ordner>/render.json unter blender.stark; FUNCTION_BREITE, FUNCTION_SPP und FUNCTION_PROCS überschreiben sie.
set -u
SCHRITT=${1:-}; ORDNER=${2:-}
BASIS=${BASIS:-/workspace/function}; ZWEIG=${ZWEIG:-claude/nice-galileo-neyrpn}; QUELLE=${QUELLE:-https://github.com/berkoo-o/Berkant-Sertkaya.git}
P=$BASIS/projekt; W=$BASIS/werkzeug; B=$BASIS/blender; WWW=$BASIS/www; PY=$B/bin/python
NODE_V=22.23.5; UV_V=0.11.32; BPY_V=5.3.1
export DEBIAN_FRONTEND=noninteractive PATH="$W/node/bin:$W/uv:$PATH" UV_CACHE_DIR=$W/uv-cache UV_PYTHON_INSTALL_DIR=$W/python PLAYWRIGHT_BROWSERS_PATH=${PLAYWRIGHT_BROWSERS_PATH:-$W/browser} PYTHONUTF8=1
export GIT_HTTP_LOW_SPEED_LIMIT=1000 GIT_HTTP_LOW_SPEED_TIME=60; CURL="curl -fsSL --connect-timeout 20 --speed-limit 20000 --speed-time 60"
mkdir -p "$BASIS" "$W" "$WWW"
sagt() { echo "[$(date -u +%H:%M:%S)] $*"; }
stirb() { sagt "FEHLER: $*"; echo "fehler: $*" > "$BASIS/zustand"; exit 1; }
versuche() { local n; for n in 1 2 3; do "$@" && return 0; sagt "noch einmal: $1 (Versuch $n)"; sleep $((n * 5)); done; return 1; }

kerne() {   # wirklich zugeteilte Prozessorkerne (Container sehen sonst alle Kerne des großen Rechners)
  local q=max z=100000 k; [ -r /sys/fs/cgroup/cpu.max ] && read -r q z < /sys/fs/cgroup/cpu.max
  if [ "$q" != max ]; then k=$((q / z)); else k=${RUNPOD_CPU_COUNT:-$(nproc)}; fi
  [ "$k" -ge 1 ] || k=1; echo "$k"
}

programme() {
  if [ -z "${OHNE_APT:-}" ]; then
    versuche apt-get update -qq || return 1
    versuche apt-get install -y -qq --no-install-recommends git curl ca-certificates xz-utils procps ffmpeg libgl1 libegl1 libxrender1 libxi6 libxkbcommon0 libxxf86vm1 libxfixes3 libsm6 libice6 libgomp1 > "$BASIS/apt.log" 2>&1 || { tail -5 "$BASIS/apt.log"; return 1; }
  fi
  ffmpeg -hide_banner -encoders 2>/dev/null | grep -q libx264 || { sagt 'ffmpeg ohne libx264'; return 1; }
}
node_holen() {
  [ -x "$W/node/bin/node" ] && return 0
  versuche $CURL -o "$W/node.tar.xz" "https://nodejs.org/dist/v$NODE_V/node-v$NODE_V-linux-x64.tar.xz" && mkdir -p "$W/node" && tar -xJf "$W/node.tar.xz" -C "$W/node" --strip-components=1 && rm -f "$W/node.tar.xz" && "$W/node/bin/node" --version > /dev/null
}
blender_holen() {
  if ! "$PY" -c "import bpy, numpy, scipy, PIL, cv2; assert bpy.app.version_string.startswith('$BPY_V')" 2> /dev/null; then
    if [ ! -x "$W/uv/uv" ]; then
      mkdir -p "$W/uv"; versuche $CURL -o "$W/uv.tar.gz" "https://github.com/astral-sh/uv/releases/download/$UV_V/uv-x86_64-unknown-linux-gnu.tar.gz" || return 1
      tar -xzf "$W/uv.tar.gz" -C "$W/uv" --strip-components=1 || return 1
    fi
    versuche "$W/uv/uv" -q python install 3.13 || return 1
    [ -x "$PY" ] || "$W/uv/uv" -q venv --python 3.13 "$B" || return 1
    versuche "$W/uv/uv" -q pip install --python "$PY" "bpy==$BPY_V" numpy==2.5.5 scipy==1.18.1 pillow==13.0.0 opencv-python-headless || return 1
  fi
  "$PY" -c "import bpy, cv2; print('Blender', bpy.app.version_string, '· OpenCV', cv2.__version__)" 2> /dev/null
}
projekt_holen() {   # nur kit und die Ordner dieses Videos, ohne Verlauf und ohne fertige Videos
  export GIT_TERMINAL_PROMPT=0; local cwd g="git -C $P"
  [ -d "$P/.git" ] || { rm -rf "$P"; versuche git clone -q --depth 1 --filter=blob:none --no-checkout -b "$ZWEIG" "$QUELLE" "$P" || return 1; }
  versuche $g fetch -q --depth 1 --filter=blob:none origin "${STAND:-$ZWEIG}" || return 1   # STAND=<voller Commit> legt den Stand fest
  cwd=$($g show "FETCH_HEAD:$ORDNER/render.json" | grep -o '"cwd": *"[^"]*"' | head -1 | sed 's/.*"cwd": *"//; s/"$//'); [ -n "$cwd" ] || { sagt "$ORDNER/render.json hat keinen Block blender"; return 1; }
  $g config core.sparseCheckout true; $g config core.sparseCheckoutCone false; mkdir -p "$P/.git/info"
  printf '%s\n' '/*' '!/*/' '/kit/' '/schrift/' "/$ORDNER/" "/${cwd%%/*}/" '!/*/renders/' '!/*/social/' > "$P/.git/info/sparse-checkout"
  versuche $g reset -q --hard FETCH_HEAD || return 1
  sagt "Projekt: $($g log -1 --format='%h %s' | cut -c1-90)"
}
pakete() {
  cd "$P" || return 1
  [ -d node_modules/playwright ] || versuche npm install --no-package-lock --no-audit --no-fund --loglevel=error || return 1
  if [ -z "${OHNE_APT:-}" ]; then versuche npx playwright install --with-deps chromium > "$BASIS/browser.log" 2>&1 || { tail -5 "$BASIS/browser.log"; return 1; }; fi
  node -e "import('playwright').then(async ({chromium}) => { const b = await chromium.launch(); await b.close(); })" || return 1
}
optix_nachladen() {   # fehlen im Container die Raytracing-Bibliotheken des Treibers, kommen genau die der laufenden Treiberfassung dazu
  local v d l; v=$(nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -1) || return 1; d=/usr/lib/x86_64-linux-gnu
  ldconfig -p | grep -q 'libnvoptix.so.1' && return 0
  sagt "OptiX fehlt im Container, lade die Bibliotheken zu Treiber $v"; l=$W/treiber.run
  $CURL -o "$l" "https://us.download.nvidia.com/XFree86/Linux-x86_64/$v/NVIDIA-Linux-x86_64-$v.run" || $CURL -o "$l" "https://us.download.nvidia.com/tesla/$v/NVIDIA-Linux-x86_64-$v.run" || return 1
  rm -rf "$W/treiber"; sh "$l" --extract-only --target "$W/treiber" > /dev/null 2>&1 || return 1
  mkdir -p /usr/share/nvidia; cp "$W/treiber/nvoptix.bin" /usr/share/nvidia/ 2> /dev/null; cp "$W/treiber/libnvoptix.so.$v" "$W/treiber/libnvidia-rtcore.so.$v" "$d/" || return 1
  local g; for g in libnvidia-gpucomp libnvidia-ptxjitcompiler; do [ -e "$d/$g.so.$v" ] || cp "$W/treiber/$g.so.$v" "$d/" 2> /dev/null; done
  ln -sf "libnvoptix.so.$v" "$d/libnvoptix.so.1"; ldconfig; rm -rf "$W/treiber" "$l"
}
grafikkarte() {
  rm -f "$BASIS/gpu"
  if ! command -v nvidia-smi > /dev/null; then echo '' > "$BASIS/gpu"; sagt 'keine NVIDIA-Karte gefunden, es rechnet der Prozessor'; [ -n "${OHNE_GPU:-}" ]; return; fi
  nvidia-smi --query-gpu=name,driver_version,memory.total,utilization.gpu --format=csv,noheader
  local t z ist soll; ist=$(nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -1 | cut -d. -f1); soll=$(grep -rhos 'optix_minimum_driver_version = "[0-9]*' "$B"/lib/python3.*/site-packages/bpy/*/scripts/addons_core/cycles/properties.py | grep -o '[0-9]*$' | head -1)
  [ "${ist:-0}" -ge "${soll:-580}" ] || { sagt "Der Treiber dieses Rechners ist zu alt: $ist, Blender $BPY_V braucht mindestens ${soll:-580}. Bitte einen anderen Rechner mieten (CUDA 13.0 oder neuer verlangen)."; return 1; }
  for t in OPTIX CUDA; do
    [ $t = OPTIX ] && { optix_nachladen || sagt 'OptiX-Bibliotheken ließen sich nicht nachladen'; }
    z=$(cd "$P/kit" && timeout 600 "$PY" gpu_test.py $t 2> "$BASIS/gpu_$t.log" | grep '^GPU-OK')
    [ -n "$z" ] && { echo $t > "$BASIS/gpu"; sagt "$z ($t)"; return 0; }
    sagt "$t geht nicht: $(tail -2 "$BASIS/gpu_$t.log" | tr '\n' ' ' | cut -c1-300)"
  done
  return 1
}

webordner() {   # geheimer Ordner im Webserver (Port 8000), nur zum Abholen; setzt G
  local s; [ -s "$BASIS/pfad" ] || head -c 18 /dev/urandom | od -An -tx1 | tr -d ' \n' > "$BASIS/pfad"
  G=$WWW/$(cat "$BASIS/pfad"); mkdir -p "$G"; : > "$WWW/index.html"; : > "$G/index.html"; s=$(command -v python3 || ls "$PY" 2> /dev/null)
  [ -z "$s" ] || pgrep -f 'http.server 8000' > /dev/null || (exec 9>&-; cd "$WWW" && setsid nohup "$s" -m http.server 8000 --bind 0.0.0.0 > "$BASIS/www.log" 2>&1 < /dev/null 9>&- &)
}

sperre() { exec 9> "$BASIS/sperre"; flock -n 9 || { sagt "es läuft schon ein Durchlauf ($(cat "$BASIS/zustand" 2> /dev/null)), bitte erst abwarten"; exit 1; }; }   # nie zwei Durchläufe zugleich
umgebung() {   # Einstellungen für render-pc.mjs und run.py
  sperre
  [ -f "$P/$ORDNER/render.json" ] || stirb "erst einrichten: $P/$ORDNER/render.json fehlt"
  local k; k=$(kerne); export FUNCTION_VENV_PY=$PY FUNCTION_STARK=1 FUNCTION_KEIN_UPLOAD=1 FAEDEN=${FAEDEN:-$k}; FUNCTION_GPU=$(cat "$BASIS/gpu" 2> /dev/null); export FUNCTION_GPU
  [ -n "$FUNCTION_GPU" ] || [ -n "${OHNE_GPU:-}" ] || stirb 'keine geprüfte Grafikkarte, erst „einrichten“ erfolgreich abschließen'
  [ -n "$FUNCTION_GPU" ] && export FUNCTION_OIDN_GPU=1 FUNCTION_NUR_GPU=1
  sagt "Karte: ${FUNCTION_GPU:-Prozessor} · $k Kerne"
}

[ -z "${NUR_FUNKTIONEN:-}" ] || return 0   # kit/mietrechner_three.sh übernimmt nur die Funktionen oben
case "$SCHRITT" in
einrichten)
  [ -n "$ORDNER" ] || stirb 'Ordner fehlt'; echo einrichten > "$BASIS/zustand"; sagt "Richte ein: $ORDNER"
  programme || stirb 'Systemprogramme'
  node_holen & a=$!; blender_holen & b=$!; projekt_holen & c=$!
  wait $a || stirb 'Node'; wait $c || stirb 'Projekt'; wait $b || stirb 'Blender'
  pakete || stirb 'Pakete oder Browser'
  grafikkarte || stirb 'Grafikkarte'
  echo eingerichtet > "$BASIS/zustand"; sagt 'FERTIG eingerichtet' ;;
probe)
  umgebung; echo probe > "$BASIS/zustand"; rm -rf "$BASIS/probe"; mkdir -p "$BASIS/probe"
  "$PY" - "$P" "$ORDNER" "$BASIS/probe" << 'EOF' || stirb 'Probe'
import json, os, re, subprocess, sys, time; from concurrent.futures import ThreadPoolExecutor
P, ordner, ziel = sys.argv[1:4]; B = json.load(open(f'{P}/{ordner}/render.json'))['blender']; S = B.get('stark', {}); E = os.environ
breite = E.get('FUNCTION_BREITE') or str(S.get('breite', 1080)); spp = E.get('FUNCTION_SPP') or str(S.get('spp', 32)); procs = int(E.get('FUNCTION_PROCS') or S.get('procs', B.get('procs', 2)))
teile = []
for c in B['cmds']:
    i = c.index('anim'); a, b = int(c[i + 4]), int(c[i + 5]); m = (a + b) // 2; teile.append((c[:i], a, b, m))
def lauf(t):
    c, a, b, m = t; name = f'{c[-1]}_{a:04d}'; o = f'{ziel}/{name}'
    r = subprocess.run([sys.executable, *c, 'anim', breite, spp, o, str(m), str(m + 3)], cwd=f"{P}/{B['cwd']}", env={**E, **B.get('env', {})}, capture_output=True, text=True)
    z = [float(x) for x in re.findall(r'^F \d+ ([\d.]+)', r.stdout, re.M)]; auf = re.search(r'^Aufbau ([\d.]+)', r.stdout, re.M)
    if len(z) < 3: print(f'✖ {name}: Ende mit {r.returncode}, {len(z)} von 3 Bildern: {(r.stdout[-400:] + chr(10) + r.stderr[-400:])}', flush=True); return None
    s = min(z[1:]); print(f"✔ {name}: Aufbau {auf.group(1) if auf else '?'} s, erstes Bild {z[0]} s, danach {z[1]} und {z[2]} s je Bild · {b - a} Bilder", flush=True); return s * (b - a) + float(auf.group(1) if auf else 0) + z[0]
t0 = time.time(); print(f'{len(teile)} Abschnitte, {breite} px, {spp} Abtastungen, {procs} nebeneinander', flush=True)
with ThreadPoolExecutor(procs) as X: L = list(X.map(lauf, teile))
if None in L: sys.exit(1)
print(f'PROBE: das ganze Video dauert etwa {sum(L) / procs / 60:.0f} Minuten (dazu rund 10 Minuten für Text, Filter und Schnitt); die Probe selbst {time.time() - t0:.0f} s', flush=True)
from PIL import Image, ImageDraw; import glob
G = [sorted(glob.glob(f'{ziel}/{c[-1]}_{a:04d}/f*.png'))[1] for c, a, b, m in teile]; I = [Image.open(g).convert('RGB').resize((270, 480), Image.LANCZOS) for g in G]; n = 5; W = Image.new('RGB', (n * 270, -(-len(I) // n) * 480))
for k, i in enumerate(I): ImageDraw.Draw(i).text((6, 4), G[k].split('/')[-2], fill='yellow'); W.paste(i, (k % n * 270, k // n * 480))
W.save(f'{ziel}/bogen.jpg', quality=82)
EOF
  echo geprobt > "$BASIS/zustand"; sagt 'FERTIG geprobt' ;;
klein|rendern)
  umgebung; Z=''; [ "$SCHRITT" = klein ] && { Z=_klein; export FUNCTION_ZUSATZ=$Z FUNCTION_BREITE=${FUNCTION_BREITE:-540} FUNCTION_SPP=${FUNCTION_SPP:-8} FUNCTION_PROCS=${FUNCTION_PROCS:-4} SCHNELL=1; }
  AUS=$P/pc-out/$ORDNER$Z; echo "$SCHRITT" > "$BASIS/zustand"; cd "$P" || exit 1; date +%s > "$BASIS/beginn"
  node render-pc.mjs "$ORDNER" || stirb "Render, siehe oben und $AUS/blender.log"
  webordner
  O=video${Z}_$(date -u +%H%M%S); G=$G/$O; mkdir -p "$G"; : > "$G/index.html"      # jedes Mal ein frischer Ordner
  for f in "$AUS"/*.mp4; do split -b 45M -d -a 2 "$f" "$G/$(basename "$f").part"; done
  (cd "$AUS" && sha256sum ./*.mp4) > "$G/pruefsummen.txt"; ls "$G" > "$G/liste.txt"
  curl -fsS -m 20 -o /dev/null "http://127.0.0.1:8000/$(cat "$BASIS/pfad")/$O/liste.txt" || { pkill -f 'http.server 8000'; sleep 1; webordner; sagt 'Webserver neu gestartet'; }
  echo "fertig: $SCHRITT" > "$BASIS/zustand"; sagt "FERTIG: $SCHRITT in $((($(date +%s) - $(cat "$BASIS/beginn")) / 60)) Minuten, abholen unter $O/liste.txt" ;;
teil)
  umgebung; echo teil > "$BASIS/zustand"; cd "$P" || exit 1; FUNCTION_NUR=${3:?Szenen fehlen} node render-pc.mjs "$ORDNER" || stirb "Teil $3"; echo "fertig: teil $3" > "$BASIS/zustand"; sagt "FERTIG: teil $3" ;;
ansehen)   # nur zum Lesen: schreibt alle paar Sekunden Stand, Protokoll ($BASIS/protokoll.txt), Kontaktbogen und kleine Kopien der fertigen Bilder in den Web-Ordner
  webordner; [ -f "$P/kit/miet_vorschau.py" ] && { nice "$PY" "$P/kit/miet_vorschau.py" "$P/pc-out/$ORDNER" "$G/bilder" > "$BASIS/vorschau.log" 2>&1 & }
  while :; do
    webordner; { date -u +%H:%M:%S; bash "$0" stand "$ORDNER"; tail -c 6000 "$BASIS/protokoll.txt"; } > "$G/stand.tmp" 2>&1; mv -f "$G/stand.tmp" "$G/stand.txt"
    cp -u "$BASIS/probe/bogen.jpg" "$G/probe.jpg" 2> /dev/null; ls "$G" > "$G/liste.txt"; sleep 5
  done ;;
stand)
  AUS=$P/pc-out/$ORDNER; case "$(cat "$BASIS/zustand" 2> /dev/null)" in *klein*) AUS=${AUS}_klein ;; esac; d=$(ls -d "$AUS"/bilder_* 2> /dev/null | head -1); n=0; [ -n "$d" ] && n=$(find "$d" -maxdepth 1 -name 'f*.png' -size +5k | wc -l)
  echo "Zustand: $(cat "$BASIS/zustand" 2> /dev/null) · $n Bilder · $(find "$AUS/gefiltert" -name '*.png' 2> /dev/null | wc -l) gefiltert · frei $(df -h "$BASIS" | awk 'END{print $4}') · $(nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader 2> /dev/null | head -1)"
  [ -f "$AUS/blender.log" ] && grep -E 'Error|Traceback|MemoryError|out of memory' "$AUS/blender.log" | tail -3; true ;;
wache)
  h=${2:-4}; id=$(tr '\0' '\n' < /proc/1/environ | sed -n 's/^RUNPOD_POD_ID=//p'); key=$(tr '\0' '\n' < /proc/1/environ | sed -n 's/^RUNPOD_API_KEY=//p'); [ -n "$id" ] || stirb 'keine Runpod-Kennung gefunden'
  z=$(RUNPOD_API_KEY=$key bash -c 'curl -s -o /dev/null -m 30 -w "%{http_code}" -H "Authorization: Bearer $RUNPOD_API_KEY" "https://rest.runpod.io/v1/pods/$0"' "$id"); [ "$z" = 200 ] || stirb "Runpod nimmt den Schlüssel dieses Rechners nicht an ($z), die Notbremse würde nicht greifen"
  [ -f "$BASIS/wache.pid" ] && kill "$(cat "$BASIS/wache.pid")" 2> /dev/null
  RUNPOD_API_KEY=$key setsid nohup bash -c 'sleep "$1"; for i in $(seq 60); do curl -fsS -m 30 -X POST "https://rest.runpod.io/v1/pods/$0/stop" -H "Authorization: Bearer $RUNPOD_API_KEY" && break; sleep 60; done' "$id" $((h * 3600)) > "$BASIS/wache.log" 2>&1 < /dev/null 9>&- & echo $! > "$BASIS/wache.pid"; sagt "Notbremse: hält diesen Rechner in $h Stunden an" ;;
*) sed -n '2,14p' "$0"; exit 2 ;;
esac; exit
