#!/usr/bin/env python3
"""Validate an Android applicationId / iOS bundle id for a new app.

Usage: python3 check_app_id.py <app-id>
Exit 0 when acceptable, 1 with one line per problem otherwise.
"""
import getpass
import re
import subprocess
import sys

SEGMENT_RE = re.compile(r"^[a-z][a-z0-9]*$")
PLACEHOLDERS = {"example", "test", "demo", "template", "sample", "app_template", "yourcompany", "mycompany"}
ENVIRONMENTS = {"dev", "prod", "staging", "debug", "release"}
KEYWORDS = {
    "abstract", "assert", "boolean", "break", "byte", "case", "catch", "char", "class", "const",
    "continue", "default", "do", "double", "else", "enum", "extends", "final", "finally", "float",
    "for", "goto", "if", "implements", "import", "instanceof", "int", "interface", "long", "native",
    "new", "package", "private", "protected", "public", "return", "short", "static", "strictfp",
    "super", "switch", "synchronized", "this", "throw", "throws", "transient", "try", "void",
    "volatile", "while", "null", "true", "false", "fun", "val", "var", "object", "when", "in", "is",
}
MAX_LENGTH = 40


def git_config(key: str) -> str:
    try:
        return subprocess.run(["git", "config", key], capture_output=True, text=True).stdout.strip()
    except OSError:
        return ""


def personal_tokens() -> set[str]:
    raw = [git_config("user.name"), git_config("user.email").split("@")[0], getpass.getuser()]
    tokens = set()
    for value in raw:
        for part in re.split(r"[^A-Za-z0-9]+", value.lower()):
            if len(part) >= 4:
                tokens.add(part)
    return tokens


def problems(app_id: str) -> list[str]:
    found = []
    segments = app_id.split(".")
    if len(segments) < 2 or len(segments) > 3:
        found.append("use 2 or 3 dot-separated segments, e.g. app.agendapet")
    if len(app_id) > MAX_LENGTH:
        found.append(f"longer than {MAX_LENGTH} characters")
    for seg in segments:
        if not SEGMENT_RE.match(seg):
            found.append(f"segment {seg!r}: lowercase letters and digits only, starting with a letter (no '-', '_' or uppercase)")
        if seg in KEYWORDS:
            found.append(f"segment {seg!r} is a Java/Kotlin keyword")
        if seg in PLACEHOLDERS:
            found.append(f"segment {seg!r} is a placeholder")
        if seg in ENVIRONMENTS:
            found.append(f"segment {seg!r} is an environment suffix; this template has no flavors")
    lowered = app_id.lower()
    for token in sorted(personal_tokens()):
        if token in lowered:
            found.append(f"contains {token!r}, which matches your git/OS identity")
    return found


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    issues = problems(sys.argv[1])
    for issue in issues:
        print(f"PROBLEM {issue}")
    if not issues:
        print(f"ok: {sys.argv[1]}")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
