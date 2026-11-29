#!/usr/bin/env bash
# Runs sisakulint v0.4.2 (the binary given) and v0.4.1 ($SISAKULINT_OLD) on the
# fixtures and writes the transcripts the page shows. Every output line in the
# video comes from these runs.
# Usage: SISAKULINT_OLD=<v0.4.1 binary> capture.sh <v0.4.2 binary> <fixture dir> <out dir>
set -u
NEW=$(realpath "$1"); FIX=$(realpath "$2"); OUT=$(realpath "$3")
OLD=$(realpath "${SISAKULINT_OLD:?set SISAKULINT_OLD to a sisakulint v0.4.1 binary}")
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

cd "$FIX/call-path"
run text.txt "sisakulint --root . --rule untrusted-checkout" -- "$NEW" --root . --rule untrusted-checkout
for f in a c; do
  run readall.txt "sisakulint --root . --rule untrusted-checkout --format line --read-all .github/workflows/$f.yml" -- \
    "$NEW" --root . --rule untrusted-checkout --format line --read-all ".github/workflows/$f.yml"
done

# the same command with v0.4.1 and with v0.4.2
for d in if-matrix self-hosted; do
  cd "$FIX/$d"
  run "$d.txt" "sisakulint-0.4.1 --root . --format line" -- "$OLD" --root . --format line
  run "$d.txt" "sisakulint-0.4.2 --root . --format line" -- "$NEW" --root . --format line
done
echo "captured into $OUT"
