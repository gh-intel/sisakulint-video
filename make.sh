#!/usr/bin/env bash
# Builds one video from the real output of a sisakulint binary.
# Usage: ./make.sh <video> <sisakulint binary> [--still <t> ...]
#   ./make.sh call-path ~/bin/sisakulint            -> out/call-path/call-path.mp4
#   ./make.sh call-path ~/bin/sisakulint --still 3 30 -> out/call-path/still-<t>.png (check the layout)
set -euo pipefail
ROOT=$(cd "$(dirname "$0")" && pwd)
VIDEO=${1:?video name, a directory under videos/}
SL=$(realpath "${2:?sisakulint binary}")
shift 2
VDIR=$ROOT/videos/$VIDEO
FIX=$ROOT/fixtures/$VIDEO
# a video can share the fixtures of another video (videos/<name>/FIXTURES names it)
[ -f "$VDIR/FIXTURES" ] && FIX=$ROOT/fixtures/$(cat "$VDIR/FIXTURES")
OUT=$ROOT/out/$VIDEO
[ -d "$VDIR" ] || { echo "no videos/$VIDEO" >&2; exit 64; }
mkdir -p "$OUT"

# tools: Python with pyopenjtalk (TTS), Node with playwright-core (frames), ffmpeg and jq
if [ ! -x "$ROOT/.venv/bin/python" ]; then
  uv venv -q -p 3.12 "$ROOT/.venv"
  uv pip install -q -p "$ROOT/.venv/bin/python" -r "$ROOT/tools/requirements.txt"
fi
[ -d "$ROOT/render/node_modules" ] || (cd "$ROOT/render" && npm ci --silent)

bash "$VDIR/capture.sh" "$SL" "$FIX" "$OUT"
"$ROOT/.venv/bin/python" "$ROOT/tools/narrate.py" "$VDIR" "$FIX" "$OUT"
cp "$VDIR/page.html" "$OUT/page.html"

if [ "${1:-}" = "--still" ]; then
  shift
  node "$ROOT/render/render.js" still "$OUT" "$OUT/still" "$@"
  ls "$OUT"/still-*.png
else
  nice -n 19 node "$ROOT/render/render.js" video "$OUT" "$OUT/$VIDEO.mp4"
  ffprobe -v error -show_entries format=duration,size -of compact "$OUT/$VIDEO.mp4"
fi
