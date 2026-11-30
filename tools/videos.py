#!/usr/bin/env python3
"""Decide which videos to build and the sisakulint versions, title and language of a video.

Every answer comes from the directory videos/<name>/ and the changed paths alone:
  FIXTURES     the fixture directory the video shares (default: its own name)
  VERSION      the sisakulint version, for a video whose name is not v<version>[-en]
  OLD_VERSION  the older sisakulint version a release video compares against
  TITLE        the title shown on the documentation site

Usage:
  videos.py changed <base> <head>   names of the videos changed from the merge base of <base> and <head>
                                    to <head>, one per line
  videos.py versions <name>         "<new> <old>" ("-" when the video has no older version)
  videos.py meta <name> <mp4>       the JSON published next to the video
"""
import json
import re
import subprocess
import sys
from pathlib import Path

SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
RELEASE_NAME = re.compile(r"^v(\d+\.\d+\.\d+)(-en)?$")
ROOT = Path(__file__).resolve().parents[1]


def _read(path: Path) -> str | None:
    return path.read_text().strip() if path.is_file() else None


def _fixture(name: str, root: Path) -> str:
    return _read(root / "videos" / name / "FIXTURES") or name


def changed_videos(paths: list[str], root: Path) -> list[str]:
    """The videos under root/videos whose own directory or fixture directory a path is in."""
    videos = sorted(p.name for p in (root / "videos").iterdir() if p.is_dir())
    out = []
    for name in videos:
        prefixes = (f"videos/{name}/", f"fixtures/{_fixture(name, root)}/")
        if any(p.startswith(prefixes) for p in paths):
            out.append(name)
    return out


def _semver(value: str, what: str) -> str:
    if not SEMVER.match(value):
        raise ValueError(f"{what} is not a version of the form 1.2.3: {value!r}")
    return value


def versions(name: str, root: Path) -> tuple[str, str | None]:
    d = root / "videos" / name
    m = RELEASE_NAME.match(name)
    if m:
        new = m.group(1)
    else:
        new = _read(d / "VERSION")
        if new is None:
            raise ValueError(f"videos/{name}/VERSION is missing")
        new = _semver(new, f"videos/{name}/VERSION")
    old = _read(d / "OLD_VERSION")
    if old is not None:
        old = _semver(old, f"videos/{name}/OLD_VERSION")
    return new, old


def meta(name: str, root: Path, duration: float) -> dict:
    title = _read(root / "videos" / name / "TITLE")
    if not title:
        raise ValueError(f"videos/{name}/TITLE is missing or empty")
    return {
        "name": name,
        "title": title.splitlines()[0],
        "version": versions(name, root)[0],
        "language": "en" if name.endswith("-en") else "ja",
        "duration": round(duration, 1),
    }


def _duration(mp4: str) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
        check=True, capture_output=True, text=True,
    ).stdout
    return float(out.strip())


def main(argv: list[str]) -> int:
    if len(argv) == 3 and argv[0] == "changed":
        paths = subprocess.run(
            ["git", "diff", "--name-only", f"{argv[1]}...{argv[2]}"], cwd=ROOT,
            check=True, capture_output=True, text=True,
        ).stdout.splitlines()
        for name in changed_videos(paths, ROOT):
            print(name)
    elif len(argv) == 2 and argv[0] == "versions":
        new, old = versions(argv[1], ROOT)
        print(new, old or "-")
    elif len(argv) == 3 and argv[0] == "meta":
        print(json.dumps(meta(argv[1], ROOT, _duration(argv[2])), ensure_ascii=False))
    else:
        print(__doc__, file=sys.stderr)
        return 64
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
