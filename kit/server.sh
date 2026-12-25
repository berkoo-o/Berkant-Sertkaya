#!/bin/bash
# Startet den lokalen Webserver für alle Seiten (Port 8780), falls er noch nicht läuft:  bash kit/server.sh
# (kit/server.mjs, läuft mit Node in der Cloud und auf dem Windows-PC; dort auch direkt: node kit/server.mjs)
cd "$(dirname "$0")/.." && (curl -s -o /dev/null http://localhost:8780/ || ((nohup node kit/server.mjs >/dev/null 2>&1 &); sleep 1))
