"""
Prepares a release: sets the version in github_action_toolkit/version.py and turns the
entries under "## Unreleased" in CHANGELOG.md into the new version's section.

Usage:
    python3 devtools/prepare_release.py 0.11.0
    python3 devtools/prepare_release.py 1.0.0rc1

The Prepare release workflow (.github/workflows/prepare-release.yml) runs this and opens
the release PR. After that PR merges into main, run the Release workflow
(.github/workflows/release.yml) on main: it tags the release, publishes the GitHub
release and publishes the package to PyPI. See devtools/release.md.

Uses only the Python standard library.
"""

import re
import sys
from datetime import date
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
VERSION_FILE = REPO_ROOT / "github_action_toolkit" / "version.py"
CHANGELOG_FILE = REPO_ROOT / "CHANGELOG.md"

REPO_URL = "https://github.com/VatsalJagani/github-action-toolkit-python"
VERSION_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)((?:a|b|rc)\d+)?$")


def parse_version(version: str) -> tuple[str, str, str, str]:
    match = VERSION_RE.match(version)
    if not match:
        raise SystemExit(f"'{version}' is not a version like 0.11.0 or 1.0.0rc1 (no leading 'v').")
    major, minor, patch, suffix = match.groups()
    return major, minor, patch, suffix or ""


def read_version(version_file: Path = VERSION_FILE) -> str:
    namespace: dict[str, object] = {}
    exec(version_file.read_text(encoding="utf-8"), namespace)
    return str(namespace["VERSION"])


def set_version(version: str, version_file: Path = VERSION_FILE) -> None:
    text = version_file.read_text(encoding="utf-8")
    for name, value in zip(
        ("_MAJOR", "_MINOR", "_PATCH", "_SUFFIX"), parse_version(version), strict=True
    ):
        text, count = re.subn(rf'^{name} = ".*"$', f'{name} = "{value}"', text, flags=re.M)
        if count != 1:
            raise SystemExit(f"Couldn't find '{name} = ...' in {version_file}")
    version_file.write_text(text, encoding="utf-8")


def add_changelog_section(
    version: str, changelog_file: Path = CHANGELOG_FILE, today: date | None = None
) -> bool:
    """Puts a heading for the new version under '## Unreleased', so the entries
    collected there become that release's notes. Returns False if it is already there."""
    lines = changelog_file.read_text(encoding="utf-8").splitlines(keepends=True)
    heading_prefix = f"## [v{version}]"
    if any(line.startswith(heading_prefix) for line in lines):
        return False
    unreleased = next((i for i, line in enumerate(lines) if line.startswith("## Unreleased")), -1)
    if unreleased < 0:
        raise SystemExit(f"Couldn't find the '## Unreleased' section in {changelog_file}")
    day = (today or date.today()).isoformat()
    heading = f"{heading_prefix}({REPO_URL}/releases/tag/v{version}) - {day}\n"
    lines[unreleased + 1 : unreleased + 1] = ["\n", heading]
    changelog_file.write_text("".join(lines), encoding="utf-8")
    return True


def _sort_key(version: str) -> tuple[int, int, int, int, str]:
    """Orders versions, with a pre-release (e.g. 1.0.0rc1) before its release."""
    major, minor, patch, suffix = parse_version(version)
    return int(major), int(minor), int(patch), 0 if suffix else 1, suffix


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    new_version = sys.argv[1]
    old_version = read_version()
    if _sort_key(new_version) <= _sort_key(old_version):
        raise SystemExit(f"{new_version} isn't newer than the current version, {old_version}.")

    set_version(new_version)
    print(f"github_action_toolkit/version.py: {old_version} -> {new_version}")

    if add_changelog_section(new_version):
        print(f"CHANGELOG.md: added the v{new_version} heading under 'Unreleased'")
    else:
        print(f"CHANGELOG.md: the v{new_version} heading was already there")


if __name__ == "__main__":
    main()
