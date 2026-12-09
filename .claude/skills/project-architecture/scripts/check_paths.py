#!/usr/bin/env python3
"""Check that repo paths named in this skill still exist.

Usage: python3 check_paths.py
Scans SKILL.md and references/*.md for backtick-quoted paths that start with
lib/ or test/ and fails (exit 1) for each that is missing. Paths under
lib/features/examples and test/features/examples are exempt (disposable).
Run from the repository root.
"""
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
PATH_RE = re.compile(r"`((?:lib|test)/[A-Za-z0-9_./-]*[A-Za-z0-9_/])`")
EXEMPT = ("lib/features/examples", "test/features/examples")


def main() -> int:
    missing = []
    files = [SKILL_DIR / "SKILL.md", *sorted((SKILL_DIR / "references").glob("*.md"))]
    for file in files:
        for lineno, line in enumerate(file.read_text().splitlines(), 1):
            for path in PATH_RE.findall(line):
                if path.startswith(EXEMPT) or "<" in path:
                    continue
                if not Path(path).exists():
                    missing.append(f"{file.relative_to(SKILL_DIR)}:{lineno}: {path} does not exist")
    for entry in missing:
        print(entry)
    if not missing:
        print("ok: every named path exists")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
