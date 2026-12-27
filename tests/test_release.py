import subprocess
import sys
from pathlib import Path

import pytest

PROMOTE = Path(__file__).resolve().parents[1] / ".github/scripts/promote_changelog.py"


def promote(directory: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(PROMOTE)],
        cwd=directory,
        env={"RELEASE_VERSION": "0.2.0"},
        capture_output=True,
        text=True,
    )


def test_promote_unreleased(tmp_path: Path) -> None:
    changelog = tmp_path / "CHANGELOG.md"
    notes = "\nNew command.\n\n- See the Unreleased notes.\n\n## 0.1.0\n\nFirst release."
    changelog.write_text("# Changelog\n\n## Unreleased\n" + notes, encoding="utf-8")

    promote(tmp_path).check_returncode()

    assert changelog.read_text(encoding="utf-8") == "# Changelog\n\n## 0.2.0\n" + notes


@pytest.mark.parametrize(
    "sections",
    [
        "## 0.1.0\nFirst release.\n",
        "## Unreleased\n  \n",
        "## Unreleased\n\n## 0.1.0\nFirst release.\n",
        "## Unreleased\nChange.\n## Unreleased\nMore.\n",
        "## Unreleased\nChange.\n## 0.2.0\nAlready released.\n",
        "## 0.1.0\nFirst release.\n## Unreleased\nChange.\n",
    ],
)
def test_reject_invalid_changelog(tmp_path: Path, sections: str) -> None:
    changelog = tmp_path / "CHANGELOG.md"
    original = "# Changelog\n\n" + sections
    changelog.write_text(original, encoding="utf-8")

    result = promote(tmp_path)

    assert result.returncode != 0
    assert "CHANGELOG.md" in result.stderr
    assert changelog.read_text(encoding="utf-8") == original
