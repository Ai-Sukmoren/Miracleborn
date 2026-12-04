#!/bin/sh
# The gameplay promo: record the real game, cut it to the score, master. Run: sh edit/build.sh
# Set SHOOT=0 to reuse the clips already in edit/clips (the shoot needs a GPU and takes ~2 minutes).
set -e
LIB=/c/Users/User/lemo-opuscar
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/.." && pwd)
export LIB
PY="$LIB/.venv/Scripts/python.exe"; [ -x "$PY" ] || PY="$LIB/.venv/bin/python"
[ "${SHOOT:-1}" = "0" ] || node "$ROOT/capture/shoot.mjs"
cd "$LIB"
node core/render/events.mjs "$HERE"
node core/render/video.mjs "$HERE" --fps 24 --workers 4 --out "$HERE/out/video.mp4"
"$PY" "$ROOT/mix.py" "$HERE"                                  # the same score, this cut's foley → edit/out/mix.wav
sh core/render/mux.sh "$HERE/out/video.mp4" "$HERE/out/mix.wav" "$ROOT/toll-promo.mp4" 24 0
