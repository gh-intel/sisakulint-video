#!/usr/bin/env bash
# Runs sisakulint v0.4.4 (the binary given) and v0.4.3 ($SISAKULINT_OLD) on the
# fixtures and writes the transcripts the page shows. Every output line in the
# video comes from these runs.
# Usage: SISAKULINT_OLD=<v0.4.3 binary> capture.sh <v0.4.4 binary> <fixture dir> <out dir>
set -u
NEW=$(realpath "$1"); FIX=$(realpath "$2"); OUT=$(realpath "$3")
OLD=$(realpath "${SISAKULINT_OLD:?set SISAKULINT_OLD to a sisakulint v0.4.3 binary}")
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

for d in git-fetch ref-unknown; do
  cd "$FIX/$d"
  run "$d.txt" "sisakulint-0.4.3 --root . --format line" -- "$OLD" --root . --format line
  run "$d.txt" "sisakulint-0.4.4 --root . --format line" -- "$NEW" --root . --format line
done
# only release.yml is given, so the linter does not read deploy.yml
cd "$FIX/secrets-inherit"
for v in old new; do
  bin=$OLD; [ $v = new ] && bin=$NEW
  ver=0.4.3; [ $v = new ] && ver=0.4.4
  run secrets-inherit.txt "sisakulint-$ver --format line .github/workflows/release.yml" -- \
    "$bin" --format line .github/workflows/release.yml
done
echo "captured into $OUT"
