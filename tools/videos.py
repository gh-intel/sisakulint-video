#!/usr/bin/env python3
"""Decide which videos to build and the sisakulint versions, title and language of a video.

Every answer comes from the directory videos/<name>/ and the changed paths alone:
  FIXTURES     the fixture directory the video shares (default: its own name)
  VERSION      the sisakulint version, for a video whose name is not v<version>[-en]
  OLD_VERSION  the older sisakulint version a release video compares against
  TITLE        the title shown on the documentation site

A change to the tools every video shares (SHARED) builds call-path in a pull request, so a
broken tool fails the check before it merges.

Usage:
  videos.py changed <base> <head>   names of the videos changed from the merge base of <base> and <head>
                                    to <head>, one per line
  videos.py versions <name>         "<new> <old>" ("-" when the video has no older version)
  videos.py meta <name> <mp4>       the JSON published next to the video
  videos.py stale <published.json>  names of the release videos whose published source commit (a JSON
                                    object name -> commit, from the releases) is not their last commit
  videos.py releases [<name>...]    the release videos among the names (every one when none is given);
                                    exits 1 when a name is not a release video

Only release videos (v<version>, v<version>-en) are published; the other videos (call-path) stay in
the repository as the sample a change to the shared tools builds, and as a template.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
RELEASE_NAME = re.compile(r"^v(\d+\.\d+\.\d+)(-en)?$")
ROOT = Path(__file__).resolve().parents[1]
SHARED = ("make.sh", "render/", "tools/narrate.py", "tools/requirements.txt", "tools/ci-render.sh",
          ".github/actions/setup-render/")
SHARED_PROBE = "call-path"


def _read(path: Path) -> str | None:
    return path.read_text().strip() if path.is_file() else None


def _fixture(name: str, root: Path) -> str:
    return _read(root / "videos" / name / "FIXTURES") or name


def changed_videos(paths: list[str], root: Path) -> list[str]:
    """The videos under root/videos whose own directory or fixture directory a path is in."""
    videos = sorted(p.name for p in (root / "videos").iterdir() if p.is_dir())
    shared = any(p == s or (s.endswith("/") and p.startswith(s)) for p in paths for s in SHARED)
    out = []
    for name in videos:
        prefixes = (f"videos/{name}/", f"fixtures/{_fixture(name, root)}/")
        if any(p.startswith(prefixes) for p in paths) or (shared and name == SHARED_PROBE):
            out.append(name)
    return out


def source(name: str, root: Path) -> str | None:
    """The last commit that changed the video directory or its fixture directory (None outside git)."""
    r = subprocess.run(
        ["git", "-C", str(root), "log", "-1", "--format=%H", "--", f"videos/{name}/", f"fixtures/{_fixture(name, root)}/"],
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        return None
    return r.stdout.strip() or None


def release_videos(names: list[str], root: Path) -> list[str]:
    """The release videos among names, or every release video under root/videos when names is empty."""
    if not names:
        return sorted(p.name for p in (root / "videos").iterdir() if p.is_dir() and RELEASE_NAME.match(p.name))
    for n in names:
        if not RELEASE_NAME.match(n):
            raise ValueError(f"{n} is not a release video (v<version> or v<version>-en); only release videos are published")
    return names


def stale_videos(published: dict, root: Path) -> list[str]:
    """The release videos whose release has no source commit, or another one than their last commit."""
    return [n for n in release_videos([], root) if n not in published or published[n] != source(n, root)]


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
        "source": source(name, root),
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
    elif len(argv) >= 1 and argv[0] == "releases":
        try:
            names = release_videos(argv[1:], ROOT)
        except ValueError as e:
            print(e, file=sys.stderr)
            return 1
        for name in names:
            print(name)
    elif len(argv) == 2 and argv[0] == "stale":
        for name in stale_videos(json.loads(Path(argv[1]).read_text()), ROOT):
            print(name)
    else:
        print(__doc__, file=sys.stderr)
        return 64
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
