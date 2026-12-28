#!/bin/zsh
# guard.sh [GB free=2.5] [MB of memory=7000] : stands by while shoot.mjs films. Too little disk: holds the work (out/film/PAUSE). Too much memory: ends it after the piece (out/film/STOP). Ends with the renderer.
cd "$(dirname "$0")/../.."; G=${1:-2.5}; M=${2:-7000}; n=0
while :; do
  P=$(ps ax -o pid,command | grep "filmbin film out/film/final/job.json" | grep -v grep | awk '{print $1}' | head -1); if [ -z "$P" ]; then n=$((n+1)); [ $n -ge 4 ] && { echo "renderer has ended"; exit 0; }; sleep 15; continue; fi; n=0
  F=$(df -k . | tail -1 | awk '{print $4/1048576}'); U=$(footprint $P 2>/dev/null | awk '/phys_footprint:/{print $2; exit}')
  if awk "BEGIN{exit !($F < $G)}"; then touch out/film/PAUSE; echo "paused: only $F GB free"; exit 2; fi
  if [ -n "$U" ] && [ "$U" -gt "$M" ] 2>/dev/null; then touch out/film/STOP; echo "stopping after this piece: renderer uses $U MB"; exit 3; fi
  sleep 60
done
