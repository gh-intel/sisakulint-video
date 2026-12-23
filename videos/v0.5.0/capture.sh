#!/usr/bin/env bash
# Runs sisakulint v0.5.0 (the binary given) and v0.4.5 ($SISAKULINT_OLD) on the
# fixtures and writes the transcripts the page shows. Every output line in the
# video comes from these runs.
# Usage: SISAKULINT_OLD=<v0.4.5 binary> capture.sh <v0.5.0 binary> <fixture dir> <out dir>
set -u
NEW=$(realpath "$1"); FIX=$(realpath "$2"); OUT=$(realpath "$3")
OLD=$(realpath "${SISAKULINT_OLD:?set SISAKULINT_OLD to a sisakulint v0.4.5 binary}")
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

# --dry-run writes the diff on stdout and leaves the fixture as it is
cd "$FIX/fix-kind"
run fix-kind.txt "sisakulint-0.4.5 --root . --format line" -- "$OLD" --root . --format line
run fix-kind.txt "sisakulint-0.5.0 --root . --format line" -- "$NEW" --root . --format line
run fix-kind.txt "sisakulint-0.5.0 --root . --fix=code-injection.env-var --dry-run" -- \
  "$NEW" --root . --fix=code-injection.env-var --dry-run
# v0.4.5 has neither --add-rule nor --fail-on-quality: --rule is its way to run the rule
cd "$FIX/quality-gate"
run quality-gate.txt "sisakulint-0.4.5 --root . --format line --rule missing-timeout-minutes" -- \
  "$OLD" --root . --format line --rule missing-timeout-minutes
run quality-gate.txt "sisakulint-0.5.0 --root . --format line --add-rule missing-timeout-minutes --fail-on-quality missing-timeout-minutes" -- \
  "$NEW" --root . --format line --add-rule missing-timeout-minutes --fail-on-quality missing-timeout-minutes
cd "$FIX/env-argument"
run env-argument.txt "sisakulint-0.4.5 --root . --format line" -- "$OLD" --root . --format line
run env-argument.txt "sisakulint-0.5.0 --root . --format line" -- "$NEW" --root . --format line
echo "captured into $OUT"
