"""Promote the prepared notes before opening a release pull request."""

import os
import sys
from pathlib import Path

changelog = Path("CHANGELOG.md")
lines = changelog.read_bytes().decode("utf-8").split("\n")
headings = [i for i, line in enumerate(lines) if line.startswith("## ")]
unreleased = "## Unreleased"
release = f"## {os.environ['RELEASE_VERSION']}"

if not headings or lines[headings[0]] != unreleased or lines.count(unreleased) != 1:
    sys.exit("Start CHANGELOG.md with a single '## Unreleased' section before preparing a release")
if release in lines:
    sys.exit(f"CHANGELOG.md already contains '{release}'")

start = headings[0]
end = headings[1] if len(headings) > 1 else len(lines)
if not any(line.strip() for line in lines[start + 1 : end]):
    sys.exit("Add release notes under '## Unreleased' in CHANGELOG.md before preparing a release")

lines[start] = release
changelog.write_bytes("\n".join(lines).encode("utf-8"))
