# Lädt die Aufnahmen aus klaenge.txt (Name, ID) über kit/epidemic.mjs nach feuerwerk/sfx/<name>.48k.wav: bash feuerwerk/werkzeug/klaenge.sh (im Hauptordner, Vorhandenes bleibt)
lade() { [ -s "feuerwerk/sfx/$1.48k.wav" ] && return; d="feuerwerk/sfx/_roh/$1"; node kit/epidemic.mjs get "$2" "$d" > /dev/null && ffmpeg -v error -y -i "$d"/*.wav -ac 2 -ar 48000 -c:a pcm_s16le "feuerwerk/sfx/$1.48k.wav" && rm -r "$d" && echo "$1" || echo "FEHLT $1"; }
export -f lade; tr -d '\r' < feuerwerk/werkzeug/klaenge.txt | xargs -P 6 -L 1 bash -c 'lade "$0" "$1"'; rmdir feuerwerk/sfx/_roh 2>/dev/null; true
