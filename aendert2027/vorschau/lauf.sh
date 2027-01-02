#!/bin/bash
# rendert beide Vorschau-Clips in vier Prozessen mit je einem Kern
cd /tmp/claude-0/s/292135342584/scratchpad/st27; export PYTHONDONTWRITEBYTECODE=1 SCHNELL=1 FAEDEN=1 FPS=25; PY=../kz/venv/bin/python
$PY run.py V1 anim 486 12 clip1 0 136 > c1a.log 2>&1 &
$PY run.py V1 anim 486 12 clip1 136 273 > c1b.log 2>&1 &
$PY run.py V2 anim 486 12 clip2 0 123 > c2a.log 2>&1 &
$PY run.py V2 anim 486 12 clip2 123 245 > c2b.log 2>&1 &
wait; echo FERTIG
