#!/usr/bin/env python3
"""Decide the Issue that asks for the videos of a new sisakulint release.

Usage:
  release_issue.py plan <releases.json> <latest tag> <videos dir> <titles.txt> <out dir>

releases.json is the list of releases of gh-intel/sisakulint from the GitHub API. titles.txt
holds the titles of the Issues of this repository, open and closed, one per line. When an
Issue is to be opened, the command writes title.txt, body.md and comment-<n>.md (the release
notes, one or more comments per release, oldest first) into <out dir>; otherwise it prints
why not and writes nothing. Both exit 0.
"""
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

SEMVER = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")
# An Issue body or comment holds at most 65,536 characters; keep room for the heading.
COMMENT_LIMIT = 60000
TEMPLATE = Path(__file__).resolve().with_name("release-issue.md")


@dataclass
class Plan:
    x: str
    p: str | None
    title: str
    body: str
    comments: list[str]


def _key(tag: str) -> tuple[int, int, int] | None:
    m = SEMVER.match(tag)
    return tuple(int(g) for g in m.groups()) if m else None


def _split(heading: str, notes: str) -> list[str]:
    """The comments for one release: the heading and the notes, cut at line ends (and inside a
    line longer than a whole comment)."""
    first, more = f"## {heading}\n\n", f"## {heading}（続き）\n\n"
    out, cur = [], first
    for line in notes.splitlines(keepends=True):
        while line:
            if len(cur) + len(line) > COMMENT_LIMIT:
                if cur not in (first, more):
                    out.append(cur)
                    cur = more
                if len(cur) + len(line) > COMMENT_LIMIT:
                    # a line longer than a whole comment: cut it
                    room = COMMENT_LIMIT - len(cur)
                    out.append(cur + line[:room])
                    line = line[room:]
                    cur = more
                    continue
            cur += line
            line = ""
    out.append(cur)
    return out


def _notes_section(body: str) -> str | None:
    """The hand-written "## Notes" section of a release body, without its heading (None when absent)."""
    out, inside = [], False
    for line in body.splitlines():
        if line.strip() == "## Notes":
            inside = True
            continue
        if inside and line.startswith("## "):
            break
        if inside:
            out.append(line)
    text = "\n".join(out).strip()
    return text or None


def _release_notes(covered: list[dict]) -> str:
    """The Notes sections of the covered releases, oldest first, for the Issue body. The agent that
    writes the videos may not receive the comments of the Issue, so the body carries them."""
    parts, missing = [], []
    for r in covered:
        notes = _notes_section(r.get("body") or "")
        if notes:
            parts.append(f"### {r['tag_name']}\n\n{notes}")
        else:
            missing.append(r["tag_name"])
    if missing:
        parts.append("このほかの release には「## Notes」の節が無い: " + "、".join(missing) + "。変更は comment の release notes か、release の頁を見る。")
    return "\n\n".join(parts)


def plan(latest_tag: str, releases: list[dict], videos: set[str], titles: set[str], template: str) -> Plan | None:
    xk = _key(latest_tag)
    if xk is None:
        return None
    by_tag = {r["tag_name"]: r for r in releases}
    release = by_tag.get(latest_tag)
    if release is None or release.get("draft") or release.get("prerelease"):
        # a mistyped tag of a manual run, or a release not yet published: an Issue for it would
        # block the Issue of the real release, whose title is the same
        return None
    x = latest_tag[1:]
    title = f"v{x} の動画を作る"
    if f"v{x}" in videos or title in titles:
        return None
    published = sorted(
        ((k, r) for r in releases if not r.get("draft") and not r.get("prerelease")
         and (k := _key(r["tag_name"])) is not None and k < xk),
        key=lambda kr: kr[0],
    )
    with_video = [(k, r) for k, r in published if r["tag_name"] in videos]
    if with_video:
        pk, pr = with_video[-1]
    elif published:
        pk, pr = published[-1]
    else:
        pk, pr = None, None
    p = pr["tag_name"][1:] if pr else None
    covered = [r for k, r in published if pk is None or k > pk] + [release]
    links = "\n".join(f"- {r['tag_name']}: {r['html_url']}" for r in covered)
    body = template.format(x=x, p=p or "（無い）", release_links=links, release_notes=_release_notes(covered))
    if len(body) > COMMENT_LIMIT:
        body = template.format(x=x, p=p or "（無い）", release_links=links,
                               release_notes="（「## Notes」の節は、Issue の本文の上限を超えるので省いた。comment の release notes か、release の頁を見る。）")
    comments = [c for r in covered for c in _split(r["tag_name"], r.get("body") or "（release notes は空）")]
    return Plan(x=x, p=p, title=title, body=body, comments=comments)


def main(argv: list[str]) -> int:
    if len(argv) != 6 or argv[0] != "plan":
        print(__doc__, file=sys.stderr)
        return 64
    releases = json.loads(Path(argv[1]).read_text())
    videos = {d.name for d in Path(argv[3]).iterdir() if d.is_dir()}
    titles = set(Path(argv[4]).read_text().splitlines())
    r = plan(argv[2], releases, videos, titles, TEMPLATE.read_text())
    if r is None:
        print(f"no Issue to open for {argv[2]}: not a published release, or its video or Issue exists")
        return 0
    out = Path(argv[5])
    out.mkdir(parents=True, exist_ok=True)
    (out / "title.txt").write_text(r.title + "\n")
    (out / "body.md").write_text(r.body)
    for i, c in enumerate(r.comments, 1):
        (out / f"comment-{i:02d}.md").write_text(c)
    print(f"{r.title}: P={r.p}, {len(r.body)} characters, {len(r.comments)} comments")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
