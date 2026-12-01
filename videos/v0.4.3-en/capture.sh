#!/usr/bin/env bash
# Runs sisakulint v0.4.3 (the binary given) and v0.4.2 ($SISAKULINT_OLD) on the
# fixtures and writes the transcripts the page shows. Every output line in the
# video comes from these runs.
# Usage: SISAKULINT_OLD=<v0.4.2 binary> capture.sh <v0.4.3 binary> <fixture dir> <out dir>
set -u
NEW=$(realpath "$1"); FIX=$(realpath "$2"); OUT=$(realpath "$3")
OLD=$(realpath "${SISAKULINT_OLD:?set SISAKULINT_OLD to a sisakulint v0.4.2 binary}")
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

# the same command with v0.4.2 and with v0.4.3
cd "$FIX/private-key"
for v in old new; do
  bin=$OLD; [ $v = new ] && bin=$NEW
  ver=0.4.2; [ $v = new ] && ver=0.4.3
  run private-key.txt "sisakulint-$ver --root . --format line --rule private-key-in-secrets" -- \
    "$bin" --root . --format line --rule private-key-in-secrets
done
for d in unmasked env-guard; do
  cd "$FIX/$d"
  run "$d.txt" "sisakulint-0.4.2 --root . --format line" -- "$OLD" --root . --format line
  run "$d.txt" "sisakulint-0.4.3 --root . --format line" -- "$NEW" --root . --format line
done
echo "captured into $OUT"
