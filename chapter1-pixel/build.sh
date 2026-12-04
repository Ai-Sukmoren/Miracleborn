#!/bin/sh
# Chapter 1 pixel film: picture, events, score + sound, master. Run: sh build.sh
set -e
LIB=/c/Users/User/lemo-opuscar
HERE=$(cd "$(dirname "$0")" && pwd)
PY="$LIB/.venv/Scripts/python.exe"; [ -x "$PY" ] || PY="$LIB/.venv/bin/python"
cd "$LIB"
node core/render/events.mjs "$HERE"
node core/render/video.mjs "$HERE" --fps 24 --workers 4 --out "$HERE/out/video.mp4"
"$PY" "$HERE/mix.py"
sh core/render/mux.sh "$HERE/out/video.mp4" "$HERE/out/mix.wav" "$HERE/chapter1.mp4" 24 0
