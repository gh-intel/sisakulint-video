import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from release_issue import plan  # noqa: E402

T = "x={x} p={p}\n{release_links}\n{release_notes}\n"


def rel(tag, body="notes", draft=False, prerelease=False):
    return {"tag_name": tag, "body": body, "html_url": f"https://example.test/releases/{tag}",
            "draft": draft, "prerelease": prerelease}


R = [rel("v0.4.2", "notes 042"), rel("v0.4.1", "notes 041"), rel("v0.4.0", "notes 040"), rel("v0.3.8")]
R3 = [rel("v0.4.3")] + R
R_long = [rel("v0.4.2", "\n".join("y" * 99 for _ in range(700)))] + R[1:]


class PlanTest(unittest.TestCase):
    def test_skip_existing_video(self):
        self.assertIsNone(plan("v0.4.2", R, {"v0.4.2"}, set(), T))

    def test_skip_closed_issue(self):
        self.assertIsNone(plan("v0.4.3", R3, set(), {"v0.4.3 の動画を作る"}, T))

    def test_skip_non_semver(self):
        self.assertIsNone(plan("v0.4.3-rc1", R, set(), set(), T))

    def test_skip_tag_without_release(self):
        self.assertIsNone(plan("v0.5.0", R, set(), set(), T))

    def test_skip_draft_or_prerelease_tag(self):
        rs = [rel("v0.4.3", draft=True), rel("v0.4.4", prerelease=True)] + R
        self.assertIsNone(plan("v0.4.3", rs, set(), set(), T))
        self.assertIsNone(plan("v0.4.4", rs, set(), set(), T))

    def test_p_is_last_video(self):
        r = plan("v0.4.2", R, {"v0.4.0"}, set(), T)
        self.assertEqual((r.p, [c.splitlines()[0] for c in r.comments]), ("0.4.0", ["## v0.4.1", "## v0.4.2"]))

    def test_p_falls_back_to_previous(self):
        self.assertEqual(plan("v0.4.2", R, set(), set(), T).p, "0.4.1")

    def test_p_skips_drafts_and_prereleases(self):
        rs = [rel("v0.4.2"), rel("v0.4.1", draft=True), rel("v0.4.0", prerelease=True), rel("v0.3.8")]
        self.assertEqual(plan("v0.4.2", rs, set(), set(), T).p, "0.3.8")

    def test_p_compares_versions_not_strings(self):
        rs = [rel("v0.10.0"), rel("v0.9.0")]
        self.assertEqual(plan("v0.10.0", rs, {"v0.9.0"}, set(), T).p, "0.9.0")

    def test_long_notes_split(self):
        r = plan("v0.4.2", R_long, {"v0.4.1"}, set(), T)
        self.assertEqual(len(r.comments), 2)
        self.assertTrue(all(len(c) <= 60000 for c in r.comments))
        self.assertTrue(r.comments[1].startswith("## v0.4.2（続き）"))

    def test_overlong_line_split(self):
        rs = [rel("v0.4.2", "z" * 130000)] + R[1:]
        r = plan("v0.4.2", rs, {"v0.4.1"}, set(), T)
        self.assertTrue(all(len(c) <= 60000 for c in r.comments))
        self.assertEqual(sum(c.count("z") for c in r.comments), 130000)
        self.assertTrue(all(c.startswith("## v0.4.2（続き）") for c in r.comments[1:]))

    def test_body_has_notes_sections(self):
        body = "## Notes\n\n* New rule (#872).\n* Faster (#880).\n\n## Changelog\n* abc commit (#872)\n"
        rs = [rel("v0.4.3", body), rel("v0.4.2", "## Notes\n\n* call path (#853).\n\n## Changelog\n* def\n")] + R[1:]
        r = plan("v0.4.3", rs, {"v0.4.1"}, set(), T)
        self.assertIn("### v0.4.2\n\n* call path (#853).", r.body)
        self.assertIn("### v0.4.3\n\n* New rule (#872).\n* Faster (#880).", r.body)
        self.assertNotIn("abc commit", r.body)
        self.assertLess(r.body.index("### v0.4.2"), r.body.index("### v0.4.3"))

    def test_release_without_notes_section(self):
        r = plan("v0.4.2", R, {"v0.4.1"}, set(), T)
        self.assertNotIn("### v0.4.2", r.body)
        self.assertIn("このほかの release には", r.body)

    def test_notes_dropped_when_body_too_long(self):
        long = "## Notes\n\n" + "\n".join("* " + "z" * 97 for _ in range(700)) + "\n\n## Changelog\n"
        r = plan("v0.4.2", [rel("v0.4.2", long)] + R[1:], {"v0.4.1"}, set(), T)
        self.assertLessEqual(len(r.body), 60000)
        self.assertNotIn("zzzz", r.body)
        self.assertIn("本文の上限", r.body)

    def test_body_fields(self):
        r = plan("v0.4.2", R, {"v0.4.1"}, set(), T)
        self.assertEqual(r.title, "v0.4.2 の動画を作る")
        self.assertIn("0.4.1", r.body)
        self.assertIn(R[0]["html_url"], r.body)


if __name__ == "__main__":
    unittest.main()
