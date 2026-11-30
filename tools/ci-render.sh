#!/usr/bin/env bash
# Builds the named videos with the sisakulint release binaries each video names
# (tools/videos.py versions): bin/<version>/sisakulint, fetched once per version.
# Usage: tools/ci-render.sh <video>...   -> out/<video>/<video>.mp4
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"

fetch() {
  local v=$1
  [ -x "bin/$v/sisakulint" ] && return
  mkdir -p "bin/$v"
  curl -fsSL "https://github.com/gh-intel/sisakulint/releases/download/v$v/sisakulint_${v}_linux_amd64.tar.gz" | tar -xz -C "bin/$v" sisakulint
  "bin/$v/sisakulint" --version
}

for name in "$@"; do
  vs=$(python3 tools/videos.py versions "$name")
  read -r new old <<< "$vs"
  fetch "$new"
  if [ "$old" != - ]; then
    fetch "$old"
    export SISAKULINT_OLD="$ROOT/bin/$old/sisakulint"
  else
    unset SISAKULINT_OLD
  fi
  start=$(date +%s)
  ./make.sh "$name" "bin/$new/sisakulint"
  echo "$name took $(( $(date +%s) - start )) s"
done
