#!/usr/bin/env bash
# Prints the names of the videos a workflow builds, on one line separated by spaces.
# Usage: tools/pick-videos.sh changed <base> <head>   the videos the commits change (tools/videos.py)
#        tools/pick-videos.sh named [<names>]          the names given, or every video when empty
#        tools/pick-videos.sh stale                    the videos whose release video-<name> is missing
#                                                      or was built from another commit (needs gh and
#                                                      GH_REPO); a cancelled or failed publish run is
#                                                      made up by the next one
# Exits 1 when a name is not a directory under videos/.
set -euo pipefail
set -f
cd "$(dirname "$0")/.."
case "${1:-}" in
  changed) names=$(python3 tools/videos.py changed "$2" "$3") ;;
  named) names=${2:-$(ls videos)} ;;
  stale)
    work=$(mktemp -d)
    echo '{}' > "$work/published.json"
    tags=$(gh release list --limit 1000 --json tagName --jq '.[].tagName | select(startswith("video-"))')
    for tag in $tags; do
      name=${tag#video-}
      gh release download "$tag" --pattern "$name.json" --dir "$work/$name"
      jq --arg n "$name" --slurpfile v "$work/$name/$name.json" '. + {($n): ($v[0].source // null)}' \
        "$work/published.json" > "$work/next.json"
      mv "$work/next.json" "$work/published.json"
    done
    names=$(python3 tools/videos.py stale "$work/published.json")
    ;;
  *) echo "usage: pick-videos.sh changed <base> <head> | named [<names>] | stale" >&2; exit 64 ;;
esac
names=$(echo $names)
for n in $names; do
  if ! [[ $n =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || [ ! -d "videos/$n" ]; then
    echo "no video named $n" >&2
    exit 1
  fi
done
echo "$names"
