"""Repository hygiene tests for removing the obsolete debug script.

These tests guard the cleanup described in the goal:

- The obsolete debug script must not exist at the repository root.
- No tracked file may reference the obsolete script.
- Live code under ``src/``, ``scripts/`` and ``tests/`` must not reference the
  nonexistent template module (imported by the obsolete script).

The needles are assembled at runtime so this module does not match its own
literal scans.
"""

import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]

# Built at runtime so this test module does not itself trip the literal scans.
OBSOLETE_SCRIPT_NAME = "debug_" + "test.py"
STALE_MODULE = "goalkit" + ".templates"

# Directories that hold live code rather than historical documentation.
LIVE_CODE_DIRS = ("src", "scripts", "tests")

# File extensions worth scanning; everything else is assumed binary or irrelevant.
TEXT_SUFFIXES = {
    ".py",
    ".pyi",
    ".sh",
    ".bash",
    ".ps1",
    ".md",
    ".rst",
    ".txt",
    ".toml",
    ".ini",
    ".cfg",
    ".json",
    ".yaml",
    ".yml",
    ".html",
    ".css",
}


def _tracked_files() -> list[str]:
    """Return the repository-relative paths of all git-tracked files."""
    result = subprocess.run(
        ["git", "ls-files"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, f"git ls-files failed: {result.stderr}"
    return [line for line in result.stdout.splitlines() if line.strip()]


def _read_text(path: Path) -> str:
    """Read a file as UTF-8 text, returning an empty string for binary files."""
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return ""


def _iter_live_code_files() -> list[Path]:
    """Return all text-like files under the live-code directories."""
    files: list[Path] = []
    for directory in LIVE_CODE_DIRS:
        base = REPO_ROOT / directory
        if not base.is_dir():
            continue
        for path in base.rglob("*"):
            if path.is_file() and path.suffix in TEXT_SUFFIXES:
                files.append(path)
    return files


class TestObsoleteDebugScriptRemoved:
    """The obsolete root-level debug script must be deleted."""

    def test_obsolete_script_does_not_exist_at_repository_root(self) -> None:
        """The obsolete debug script must not exist at the repository root."""
        obsolete = REPO_ROOT / OBSOLETE_SCRIPT_NAME
        assert not obsolete.exists(), (
            f"Obsolete debug script still present: {obsolete}. It imports the "
            f"nonexistent {STALE_MODULE} module and must be deleted."
        )

    def test_no_tracked_file_references_obsolete_script(self) -> None:
        """No tracked file path or file content may reference the obsolete script."""
        tracked = _tracked_files()

        path_matches = [path for path in tracked if OBSOLETE_SCRIPT_NAME in path]
        assert not path_matches, (
            f"Tracked files still reference {OBSOLETE_SCRIPT_NAME}: {path_matches}"
        )

        content_matches: list[str] = []
        for relative_path in tracked:
            path = REPO_ROOT / relative_path
            if not path.is_file():
                continue
            text = _read_text(path)
            if OBSOLETE_SCRIPT_NAME in text:
                content_matches.append(relative_path)

        assert not content_matches, (
            f"Tracked files still mention {OBSOLETE_SCRIPT_NAME}: {content_matches}"
        )


class TestNoStaleTemplateModuleReferences:
    """Live code must not reference the nonexistent template module."""

    @pytest.mark.parametrize("directory", LIVE_CODE_DIRS)
    def test_no_references_in_directory(self, directory: str) -> None:
        """No file in a live-code directory may reference the stale module."""
        base = REPO_ROOT / directory
        if not base.is_dir():
            pytest.skip(f"{directory}/ does not exist")

        matches: list[str] = []
        for path in base.rglob("*"):
            if not path.is_file() or path.suffix not in TEXT_SUFFIXES:
                continue
            text = _read_text(path)
            if STALE_MODULE in text:
                matches.append(str(path.relative_to(REPO_ROOT)))

        assert not matches, (
            f"Live code references the nonexistent module {STALE_MODULE}: {matches}"
        )

    def test_no_references_overall(self) -> None:
        """A single aggregate check across src/, scripts/ and tests/."""
        matches: list[str] = []
        for path in _iter_live_code_files():
            text = _read_text(path)
            if STALE_MODULE in text:
                matches.append(str(path.relative_to(REPO_ROOT)))

        assert not matches, (
            f"Live code references the nonexistent module {STALE_MODULE}: {matches}"
        )
