"""
Version information for github-action-toolkit.

Follows semantic versioning (https://semver.org/), with an optional pre-release
suffix (e.g. "rc1").
"""

# Set for each release by devtools/prepare_release.py (see devtools/release.md). When
# main has a VERSION that is not released yet, the Release workflow releases it.
_MAJOR = "0"
_MINOR = "11"
_PATCH = "0"
# Pre-release suffix, e.g. "rc1"; empty for a normal release. See
# https://semver.org/#is-v123-a-semantic-version for the semantics.
_SUFFIX = ""

# Short version for display (e.g., "0.7")
VERSION_SHORT = f"{_MAJOR}.{_MINOR}"

# Full version string (e.g., "0.7.0" or "1.0.0rc1")
VERSION = f"{_MAJOR}.{_MINOR}.{_PATCH}{_SUFFIX}"
