#!/bin/sh
# Osmo360 4K fps watcher v2: light scan (label cache + small maps only)
LOG=/data/opt/fpsunlock/log.txt
while true; do
  P=$(pidof dji_gui_on_disp0)
  if [ -n "$P" ]; then
    OUT=$(/usr/bin/python3 /data/opt/fpsunlock/r611_watch.py "$P" apply 2>&1)
    case "$OUT" in
      *APPLIED*) echo "$(date '+%H:%M:%S') $OUT" >>"$LOG" ;;
    esac
  fi
  sleep 1
done
