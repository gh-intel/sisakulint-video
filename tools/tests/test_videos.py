import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from videos import changed_videos, meta, release_videos, source, stale_videos, versions  # noqa: E402


class VideosTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for d in ["videos/a", "videos/v0.4.2", "videos/v0.4.2-en", "fixtures/a", "fixtures/v0.4.2"]:
            (self.root / d).mkdir(parents=True)
        (self.root / "videos/v0.4.2-en/FIXTURES").write_text("v0.4.2\n")
        (self.root / "videos/v0.4.2-en/OLD_VERSION").write_text("0.4.1\n")
        (self.root / "videos/v0.4.2-en/TITLE").write_text("sisakulint v0.4.2\n")
        (self.root / "videos/a/VERSION").write_text("0.4.2\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_video_dir_change(self):
        self.assertEqual(changed_videos(["videos/a/scenes.py"], self.root), ["a"])

    def test_shared_fixture(self):
        self.assertEqual(changed_videos(["fixtures/v0.4.2/self-hosted/w.yml"], self.root), ["v0.4.2", "v0.4.2-en"])

    def test_deleted_video(self):
        self.assertEqual(changed_videos(["videos/gone/page.html"], self.root), [])

    def test_other_files(self):
        self.assertEqual(changed_videos(["README.md", "make.sh"], self.root), [])

    def test_shared_tool_builds_call_path(self):
        (self.root / "videos/call-path").mkdir()
        self.assertEqual(changed_videos(["make.sh"], self.root), ["call-path"])
        self.assertEqual(changed_videos(["render/render.js", "videos/a/x"], self.root), ["a", "call-path"])

    def _git(self, *args):
        return subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True, text=True).stdout.strip()

    def _repo(self):
        self._git("init", "-q")
        self._git("-c", "user.name=t", "-c", "user.email=t@t", "add", "-A")
        self._git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "one")
        return self._git("rev-parse", "HEAD")

    def test_source_is_last_commit_of_video_or_fixture(self):
        first = self._repo()
        (self.root / "fixtures/v0.4.2/w.yml").write_text("on: push\n")
        self._git("-c", "user.name=t", "-c", "user.email=t@t", "add", "-A")
        self._git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "two")
        second = self._git("rev-parse", "HEAD")
        self.assertEqual((source("a", self.root), source("v0.4.2-en", self.root)), (first, second))

    def test_stale_videos(self):
        (self.root / "videos/v0.4.2/TITLE").write_text("t\n")
        head = self._repo()
        published = {"v0.4.2": head, "v0.4.2-en": "0" * 40}
        self.assertEqual(stale_videos(published, self.root), ["v0.4.2-en"])

    def test_stale_videos_are_release_videos_only(self):
        self._repo()
        self.assertEqual(stale_videos({}, self.root), ["v0.4.2", "v0.4.2-en"])

    def test_release_videos(self):
        self.assertEqual(release_videos([], self.root), ["v0.4.2", "v0.4.2-en"])
        self.assertEqual(release_videos(["v0.4.2-en"], self.root), ["v0.4.2-en"])
        with self.assertRaises(ValueError):
            release_videos(["a"], self.root)

    def test_meta_has_source(self):
        head = self._repo()
        self.assertEqual(meta("v0.4.2-en", self.root, 50.0)["source"], head)

    def test_version_from_name(self):
        self.assertEqual(versions("v0.4.2-en", self.root), ("0.4.2", "0.4.1"))

    def test_version_file(self):
        self.assertEqual(versions("a", self.root), ("0.4.2", None))

    def test_bad_version(self):
        (self.root / "videos/a/VERSION").write_text("0.4.2; rm -rf /\n")
        with self.assertRaises(ValueError):
            versions("a", self.root)

    def test_meta(self):
        self.assertEqual(
            meta("v0.4.2-en", self.root, 50.04),
            {"name": "v0.4.2-en", "title": "sisakulint v0.4.2", "version": "0.4.2", "language": "en", "duration": 50.0,
             "source": None},
        )


if __name__ == "__main__":
    unittest.main()
