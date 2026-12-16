#!/bin/bash
# Startet den lokalen Webserver für alle Seiten (Port 8780), falls er noch nicht läuft:  bash kit/server.sh
cd "$(dirname "$0")/.." && (curl -s -o /dev/null http://localhost:8780/ || ((setsid nohup python3 -m http.server 8780 --bind 127.0.0.1 >/dev/null 2>&1 &); sleep 1))
