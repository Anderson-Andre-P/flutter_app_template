#!/usr/bin/env python3
"""Suggest the next version and draft changelog entries from commits.

Usage: python3 suggest_release.py [--since <ref>]
Reads commits since the last `v*` tag (or the whole history when there is
none), prints the current pubspec version, the suggested bump and the
commit subjects grouped by changelog section. Read-only: it changes nothing.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

SUBJECT = re.compile(r"^(?P<type>\w+)(?:\((?P<scope>[^)]*)\))?(?P<bang>!)?: (?P<text>.+)$")
SECTIONS = {"feat": "Added", "fix": "Fixed", "perf": "Changed"}
VERSION = re.compile(r"^version:\s*(\d+)\.(\d+)\.(\d+)(?:\+(\d+))?\s*$", re.M)


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def last_tag() -> str:
    result = subprocess.run(
        ["git", "describe", "--tags", "--match", "v*", "--abbrev=0"],
        capture_output=True, text=True,
    )
    return result.stdout.strip() if result.returncode == 0 else ""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--since", default=None)
    since = parser.parse_args().since or last_tag()

    match = VERSION.search(Path("pubspec.yaml").read_text())
    if not match:
        print("PROBLEM pubspec.yaml has no version: x.y.z+build")
        return 1
    major, minor, patch, build = (int(g) if g else 0 for g in match.groups())

    rng = f"{since}..HEAD" if since else "HEAD"
    raw = git("log", rng, "--format=%s%x1f%b%x1e")
    entries = []
    for record in filter(None, (r.strip("\n") for r in raw.split("\x1e"))):
        subject, _, body = record.partition("\x1f")
        parsed = SUBJECT.match(subject.strip())
        if parsed:
            breaking = bool(parsed["bang"]) or "BREAKING CHANGE" in body
            entries.append((parsed["type"], parsed["text"], breaking))

    breaking = any(e[2] for e in entries)
    has_feat = any(e[0] == "feat" for e in entries)
    has_fix = any(e[0] in ("fix", "perf") for e in entries)
    if breaking:
        bump = "minor" if major == 0 else "major"
    elif has_feat:
        bump = "minor"
    elif has_fix:
        bump = "patch"
    else:
        bump = None

    print(f"Current: {major}.{minor}.{patch}+{build}   Since: {since or 'the beginning'}   Commits: {len(entries)}")
    if bump is None:
        print("Suggested: no release (only docs/chore/test/refactor/build commits)")
        return 0
    nxt = {"major": (major + 1, 0, 0), "minor": (major, minor + 1, 0), "patch": (major, minor, patch + 1)}[bump]
    print(f"Suggested: {bump} -> {nxt[0]}.{nxt[1]}.{nxt[2]}+{build + 1}")
    print("\nDraft entries (rewrite for users, one line per feature):")
    for title in ("Added", "Changed", "Fixed"):
        lines = [f"- {text}" for t, text, _ in entries if SECTIONS.get(t) == title]
        if lines:
            print(f"\n### {title}")
            print("\n".join(lines))
    if breaking:
        print("\n### BREAKING (describe the impact):")
        print("\n".join(f"- {text}" for _, text, b in entries if b))
    return 0


if __name__ == "__main__":
    sys.exit(main())
