import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from videos import changed_videos, meta, versions  # noqa: E402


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
            {"name": "v0.4.2-en", "title": "sisakulint v0.4.2", "version": "0.4.2", "language": "en", "duration": 50.0},
        )


if __name__ == "__main__":
    unittest.main()
