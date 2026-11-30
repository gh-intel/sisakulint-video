#!/usr/bin/env bash
# Prints the names of the videos a workflow builds, on one line separated by spaces.
# Usage: tools/pick-videos.sh changed <base> <head>   the videos the commits change (tools/videos.py)
#        tools/pick-videos.sh named [<names>]          the names given, or every video when empty
# Exits 1 when a name is not a directory under videos/.
set -euo pipefail
set -f
cd "$(dirname "$0")/.."
case "${1:-}" in
  changed) names=$(python3 tools/videos.py changed "$2" "$3") ;;
  named) names=${2:-$(ls videos)} ;;
  *) echo "usage: pick-videos.sh changed <base> <head> | named [<names>]" >&2; exit 64 ;;
esac
names=$(echo $names)
for n in $names; do
  if ! [[ $n =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || [ ! -d "videos/$n" ]; then
    echo "no video named $n" >&2
    exit 1
  fi
done
echo "$names"
