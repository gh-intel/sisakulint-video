#!/usr/bin/env bash
# Runs sisakulint v0.4.5 (the binary given) and v0.4.4 ($SISAKULINT_OLD) on the
# fixtures and writes the transcripts the page shows. Every output line in the
# video comes from these runs.
# Usage: SISAKULINT_OLD=<v0.4.4 binary> capture.sh <v0.4.5 binary> <fixture dir> <out dir>
set -u
NEW=$(realpath "$1"); FIX=$(realpath "$2"); OUT=$(realpath "$3")
OLD=$(realpath "${SISAKULINT_OLD:?set SISAKULINT_OLD to a sisakulint v0.4.4 binary}")
mkdir -p "$OUT"
rm -f "$OUT"/*.txt
"$NEW" --version > "$OUT/version.txt" 2>&1

# run <file> <shown command> -- <real command...>: "$ cmd", the output, "$ echo $?" and the exit code.
run() {
  local file=$1 shown=$2; shift 3
  printf '$ %s\n' "$shown" >> "$OUT/$file"
  "$@" >> "$OUT/$file" 2>&1
  printf '$ echo $?\n%s\n' "$?" >> "$OUT/$file"
}

# v0.4.4 does not know the fact workflow.enabled (it refuses facts.json), so it runs without the file
cd "$FIX/disabled"
run disabled.txt "sisakulint-0.4.4 --root . --format line --repo octo/app" -- \
  "$OLD" --root . --format line --repo octo/app
run disabled.txt "sisakulint-0.4.5 --root . --format line --repo octo/app --facts facts.json" -- \
  "$NEW" --root . --format line --repo octo/app --facts facts.json
for d in never-true build-digest; do
  cd "$FIX/$d"
  run "$d.txt" "sisakulint-0.4.4 --root . --format line" -- "$OLD" --root . --format line
  run "$d.txt" "sisakulint-0.4.5 --root . --format line" -- "$NEW" --root . --format line
done
echo "captured into $OUT"
