#!/usr/bin/env bash
# Runs sisakulint on the fixture and writes the transcripts the page shows.
# Usage: capture.sh <sisakulint binary> <fixture dir> <out dir>
# Every line of output in the video comes from these runs; nothing is typed by hand.
set -u
SL=$(realpath "$1"); FIX=$(realpath "$2"); OUT=$(realpath "$3")
mkdir -p "$OUT"
cd "$FIX"

# run <file> <shown command> -- <real command...>: append "$ cmd", the output and "$ echo $?" with the exit code.
run() {
  local file=$1 shown=$2; shift 3
  printf '$ %s\n' "$shown" >> "$OUT/$file"
  "$@" >> "$OUT/$file" 2>&1
  printf '$ echo $?\n%s\n' "$?" >> "$OUT/$file"
}

rm -f "$OUT"/text.txt "$OUT"/json.txt "$OUT"/readall.txt
"$SL" --version > "$OUT/version.txt" 2>&1

# scene "text": the text report of the Finding with its call paths
run text.txt "sisakulint --root . --rule untrusted-checkout" -- "$SL" --root . --rule untrusted-checkout

# scene "json": the same call paths in JSON and SARIF
JQ_JSON='.findings[0].call_paths[] | map({file: .location.file.input, line: .location.line, note})'
JQ_SARIF='.runs[0].results[0].codeFlows[].threadFlows[0].locations | map("\(.location.physicalLocation.artifactLocation.uri):\(.location.physicalLocation.region.startLine)")'
"$SL" --root . --rule untrusted-checkout --format json | jq -c "$JQ_JSON" > "$OUT/json.jsonl"
"$SL" --root . --rule untrusted-checkout --format sarif | jq -c "$JQ_SARIF" > "$OUT/sarif.jsonl"
{
  printf '$ sisakulint --root . --rule untrusted-checkout --format json \\\n    | jq -c %s\n' "'$JQ_JSON'"
  cat "$OUT/json.jsonl"
  printf '$ sisakulint --root . --rule untrusted-checkout --format sarif \\\n    | jq -c %s\n' "'$JQ_SARIF'"
  cat "$OUT/sarif.jsonl"
} > "$OUT/json.txt"

# scene "readall": naming only a caller reports the Finding in the action; naming a workflow off the path does not
for f in a c; do
  run readall.txt "sisakulint --root . --rule untrusted-checkout --format line --read-all .github/workflows/$f.yml" -- \
    "$SL" --root . --rule untrusted-checkout --format line --read-all ".github/workflows/$f.yml"
done
echo "captured into $OUT"
