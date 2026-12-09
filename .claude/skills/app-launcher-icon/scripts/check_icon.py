#!/usr/bin/env python3
"""Check the launcher icon setup.

Usage: python3 check_icon.py
Reads the flutter_launcher_icons block of pubspec.yaml, then checks that
image_path is a square 1024x1024 PNG without an alpha channel. Exit 0 when
fine, 1 with one PROBLEM line per issue.
"""
from __future__ import annotations

import re
import struct
import sys
from pathlib import Path

ALPHA_COLOR_TYPES = {4, 6}


def png_info(path: Path) -> tuple[int, int, int] | None:
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height, data[25]


def main() -> int:
    pubspec = Path("pubspec.yaml").read_text()
    block = re.search(r"^flutter_launcher_icons:\n((?:[ \t].*\n?)*)", pubspec, re.M)
    if not block:
        print("PROBLEM pubspec.yaml has no flutter_launcher_icons block")
        return 1
    image = re.search(r"^\s+image_path:\s*[\"']?([^\s\"'#]+)", block.group(1), re.M)
    if not image:
        print("PROBLEM flutter_launcher_icons has no image_path")
        return 1

    problems = []
    path = Path(image.group(1))
    info = png_info(path) if path.is_file() else None
    if not path.is_file():
        problems.append(f"{path} does not exist")
    elif info is None:
        problems.append(f"{path} is not a PNG")
    else:
        width, height, color_type = info
        if (width, height) != (1024, 1024):
            problems.append(f"{path} is {width}x{height}, expected 1024x1024")
        if color_type in ALPHA_COLOR_TYPES and "remove_alpha_ios: true" not in block.group(1):
            problems.append(f"{path} has an alpha channel and remove_alpha_ios is not true")
    if "ios: true" not in block.group(1) and "android: true" not in block.group(1):
        problems.append("neither android nor ios is enabled")

    for problem in problems:
        print(f"PROBLEM {problem}")
    if not problems:
        print(f"ok: {path}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
