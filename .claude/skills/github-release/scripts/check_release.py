#!/usr/bin/env python3
"""Check that a version is ready to be tagged and released.

Usage: python3 check_release.py <version>      e.g. 1.2.3 or 1.2.3-rc.1
Run from the repository root. Verifies pubspec.yaml, CHANGELOG.md, a clean
tracked tree and a free tag name; prints the commands the owner runs next.
Exit 0 when ready, 1 with one PROBLEM line per issue.
"""
import re
import subprocess
import sys
from pathlib import Path

VERSION_RE = re.compile(r"^\d+\.\d+\.\d+(-[0-9A-Za-z.]+)?$")


def git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=root, capture_output=True, text=True, check=True
    ).stdout


def problems(root: Path, version: str) -> list[str]:
    found = []
    if not VERSION_RE.match(version):
        return [f"{version!r} is not x.y.z or x.y.z-pre"]

    pubspec = (root / "pubspec.yaml").read_text()
    match = re.search(r"^version:\s*(\d+\.\d+\.\d+)(?:\+(\d+))?\s*$", pubspec, re.M)
    if not match:
        found.append("pubspec.yaml has no version: x.y.z+build")
    else:
        if match.group(1) != version.split("-")[0]:
            found.append(f"pubspec.yaml is {match.group(1)}, the tag would be {version}: commit the version bump first")
        if not match.group(2):
            found.append("pubspec.yaml has no +BUILD number")

    changelog = root / "CHANGELOG.md"
    if not changelog.is_file():
        found.append("CHANGELOG.md does not exist")
    else:
        section = re.search(
            rf"^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[|\Z)",
            changelog.read_text(), re.M | re.S,
        )
        if not section or not section.group(1).strip():
            found.append(f"CHANGELOG.md has no filled '## [{version}]' section (the release notes come from it)")

    if git(root, "status", "--porcelain", "--untracked-files=no").strip():
        found.append("tracked files have uncommitted changes: commit or stash them first")
    if git(root, "tag", "--list", f"v{version}").strip():
        found.append(f"tag v{version} already exists")
    return found


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    version = sys.argv[1].removeprefix("v")
    root = Path.cwd()
    issues = problems(root, version)
    for issue in issues:
        print(f"PROBLEM {issue}")
    if issues:
        return 1
    branch = git(root, "rev-parse", "--abbrev-ref", "HEAD").strip()
    print(f"ok: v{version} is ready (branch {branch}). The owner runs:")
    print(f'  git tag -a v{version} -m "{version}"')
    print(f"  git push origin {branch} v{version}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
