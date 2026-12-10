import subprocess
import tempfile
import unittest
from pathlib import Path

import check_release


def run(root, *args):
    subprocess.run(args, cwd=root, check=True, capture_output=True)


class CheckReleaseTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.root = Path(self.dir.name)
        run(self.root, "git", "init", "-q")
        run(self.root, "git", "config", "user.email", "t@t")
        run(self.root, "git", "config", "user.name", "t")
        (self.root / "pubspec.yaml").write_text("name: x\nversion: 1.2.0+7\n")
        (self.root / "CHANGELOG.md").write_text(
            "# Changelog\n\n## [Unreleased]\n\n## [1.2.0] - 2026-01-01\n\n### Added\n- A thing.\n"
        )
        run(self.root, "git", "add", ".")
        run(self.root, "git", "commit", "-qm", "init")

    def tearDown(self):
        self.dir.cleanup()

    def test_ready(self):
        self.assertEqual(check_release.problems(self.root, "1.2.0"), [])

    def test_version_differs_from_pubspec(self):
        self.assertTrue(any("pubspec.yaml is 1.2.0" in p for p in check_release.problems(self.root, "1.3.0")))

    def test_missing_changelog_section(self):
        (self.root / "pubspec.yaml").write_text("name: x\nversion: 1.3.0+8\n")
        run(self.root, "git", "commit", "-qam", "bump")
        self.assertTrue(any("no filled" in p for p in check_release.problems(self.root, "1.3.0")))

    def test_dirty_tree_and_existing_tag(self):
        run(self.root, "git", "tag", "v1.2.0")
        (self.root / "pubspec.yaml").write_text("name: x\nversion: 1.2.0+7\n# edit\n")
        found = check_release.problems(self.root, "1.2.0")
        self.assertTrue(any("uncommitted" in p for p in found))
        self.assertTrue(any("already exists" in p for p in found))

    def test_prerelease_version_is_accepted_format(self):
        self.assertEqual(check_release.problems(self.root, "bad"), ["'bad' is not x.y.z or x.y.z-pre"])


if __name__ == "__main__":
    unittest.main()
