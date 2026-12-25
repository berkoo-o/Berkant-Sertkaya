#!/bin/bash
# go.sh <log> <skript> args… : startet im Hintergrund und wartet hoechstens 52 s
cd /tmp/claude-0/s/292135342584/scratchpad/emblem/r/d; . ./env.sh; L=$1; shift
if [ "$1" != w ]; then nice -n 10 nohup $PY "$@" > $L 2>&1 & fi
sleep 1; for i in $(seq 25); do grep -q -E '^FERTIG|^[0-9.]+$|Error:' $L && break; sleep 2; done; grep -E 'Error|FERTIG|^[0-9.]+$' $L | tail -3
