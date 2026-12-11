"""Tests for the commands documented in AGENTS.md.

These tests treat AGENTS.md as the contract for how to build, install, test,
and lint this repository: every command it documents must be a real command
that succeeds (or reports only clearly-noted pre-existing findings), and it
must not point at files or modules that no longer exist.

The suite deliberately invokes the documented commands as subprocesses so a
stale command fails here rather than for the next contributor.  Any nested
pytest invocation is guarded by ``NESTED_ENV`` so this module cannot recurse
into itself.
"""

from __future__ import annotations

import os
import re
import shlex
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
AGENTS_MD = REPO_ROOT / "AGENTS.md"
PYPROJECT = REPO_ROOT / "pyproject.toml"

# Set for every pytest subprocess spawned below.  The module-level skip keeps
# the documented full-suite run from collecting (and re-running) these tests.
NESTED_ENV = "GOALKIT_AGENTS_MD_NESTED_RUN"

FULL_SUITE_COMMAND = "uv run --with pytest --with pytest-cov pytest -q"

pytestmark = pytest.mark.skipif(
    os.environ.get(NESTED_ENV) == "1",
    reason="Nested pytest run spawned by the AGENTS.md command tests.",
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def agents_md_text() -> str:
    """Return the current AGENTS.md contents."""
    assert AGENTS_MD.is_file(), f"AGENTS.md is missing at {AGENTS_MD}"
    return AGENTS_MD.read_text(encoding="utf-8")


def normalized_text() -> str:
    """Return AGENTS.md with all whitespace collapsed to single spaces."""
    return re.sub(r"\s+", " ", agents_md_text())


def documented_commands() -> list[str]:
    """Extract every inline-code span (a candidate command) from AGENTS.md."""
    commands: list[str] = []
    for line in agents_md_text().splitlines():
        commands.extend(span.strip() for span in re.findall(r"`([^`\n]+)`", line))
    return commands


def find_command(
    *needles: str,
    exclude: tuple[str, ...] = (),
) -> str | None:
    """Find the first documented command containing all needles."""
    for command in documented_commands():
        lowered = command.lower()
        if all(needle.lower() in lowered for needle in needles) and not any(
            banned.lower() in lowered for banned in exclude
        ):
            return command
    return None


def require_command(*needles: str, exclude: tuple[str, ...] = ()) -> str:
    """Return a documented command or fail with the list of what was found."""
    command = find_command(*needles, exclude=exclude)
    assert command is not None, (
        f"AGENTS.md does not document a command containing {needles!r} "
        f"(found: {documented_commands()!r})"
    )
    return command


def run_documented(
    command: str,
    *,
    timeout: int = 120,
    extra_env: dict[str, str] | None = None,
    extra_args: list[str] | None = None,
) -> subprocess.CompletedProcess[str]:
    """Run a documented command from the repository root."""
    argv = shlex.split(command)
    assert argv, f"Documented command is empty: {command!r}"

    env = os.environ.copy()
    env[NESTED_ENV] = "1"
    if extra_env:
        env.update(extra_env)

    try:
        return subprocess.run(
            argv + (extra_args or []),
            cwd=REPO_ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except FileNotFoundError as exc:  # pragma: no cover - environment issue
        pytest.fail(f"Documented command {command!r} could not start: {exc}")
    except subprocess.TimeoutExpired:
        pytest.fail(
            f"Documented command {command!r} did not finish within {timeout}s"
        )


def combined_output(result: subprocess.CompletedProcess[str]) -> str:
    return f"{result.stdout}\n{result.stderr}"


def tail(output: str, limit: int = 3000) -> str:
    return output[-limit:]


# ---------------------------------------------------------------------------
# AGENTS.md content
# ---------------------------------------------------------------------------


class TestAgentsMdHasNoStaleReferences:
    def test_should_not_reference_removed_optimization_tester(self) -> None:
        assert "optimization_tester" not in agents_md_text()

    def test_should_not_reference_removed_goalkeeper_cli_package(self) -> None:
        text = agents_md_text()
        assert "goalkeeper_cli" not in text
        assert "goalkeep_cli" not in text

    def test_should_reference_the_current_goalkit_package_path(self) -> None:
        assert "src/goalkit" in agents_md_text()

    def test_should_describe_scripts_python_as_dev_scripts(self) -> None:
        text = agents_md_text()
        assert "reviewer.py" in text
        assert "generate_screenshots.py" in text
        assert "Backend logic for goal management" not in text

    def test_should_not_document_a_goalkeeper_entry_point(self) -> None:
        install_commands = [
            command
            for command in documented_commands()
            if "install" in command.lower()
        ]
        assert install_commands, "AGENTS.md documents no install command"
        for command in install_commands:
            assert "goalkeeper" not in command.lower(), command


class TestRemovedDebugScript:
    def test_should_not_have_root_debug_test_script(self) -> None:
        # Needle assembled at runtime so this module does not trip the
        # literal repo-hygiene scans in test_repo_hygiene.py.
        assert not (REPO_ROOT / ("debug_" + "test.py")).exists()


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------


class TestDocumentedBuildCommand:
    def test_should_document_uv_build(self) -> None:
        command = require_command("uv", "build")
        assert command.startswith("uv build"), command

    def test_uv_build_should_succeed_and_produce_artifacts(self, tmp_path: Path) -> None:
        command = require_command("uv", "build")
        result = run_documented(
            command,
            timeout=180,
            extra_args=["--out-dir", str(tmp_path / "dist")],
        )
        assert result.returncode == 0, tail(combined_output(result))

        dist = tmp_path / "dist"
        wheels = sorted(dist.glob("goalkit-*.whl"))
        sdists = sorted(dist.glob("goalkit-*.tar.gz"))
        assert wheels, f"uv build produced no wheel in {dist}"
        assert sdists, f"uv build produced no sdist in {dist}"


# ---------------------------------------------------------------------------
# Install
# ---------------------------------------------------------------------------


def goalkeeper_entry_point() -> str:
    data = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))
    return data["project"]["scripts"]["goalkit"]


def local_install_command() -> str:
    """Return the documented install command, preferring an isolated uv tool."""
    install_commands = [
        command
        for command in documented_commands()
        if "install" in command.lower()
        and ("uv tool install" in command.lower() or "pip install" in command.lower())
    ]
    assert install_commands, "AGENTS.md documents no install command"
    for command in install_commands:
        if "uv tool install" in command.lower():
            return command
    return install_commands[0]


class TestDocumentedInstallCommand:
    def test_entry_point_should_be_named_goalkit(self) -> None:
        assert goalkeeper_entry_point() == "goalkit:main"

    def test_install_command_should_target_the_goalkit_entry_point(self) -> None:
        command = local_install_command()
        assert "goalkit" in command.lower(), command
        assert "goalkeeper" not in command.lower(), command

    def test_install_command_should_install_a_runnable_goalkit_command(
        self, tmp_path: Path
    ) -> None:
        command = local_install_command()
        lowered = command.lower()

        if "uv tool install" in lowered:
            tool_dir = tmp_path / "uv-tools"
            bin_dir = tmp_path / "bin"
            result = run_documented(
                command,
                timeout=240,
                extra_args=["--force"],
                extra_env={
                    "UV_TOOL_DIR": str(tool_dir),
                    "UV_TOOL_BIN_DIR": str(bin_dir),
                },
            )
            assert result.returncode == 0, tail(combined_output(result))

            executable = bin_dir / "goalkit"
            assert executable.is_file(), f"uv tool install created no {executable}"

            help_result = subprocess.run(
                [str(executable), "--help"],
                capture_output=True,
                text=True,
                timeout=60,
                env={**os.environ, NESTED_ENV: "1"},
            )
            assert help_result.returncode == 0, tail(combined_output(help_result))
            assert "usage" in combined_output(help_result).lower()
        else:
            # pip-based install: a dry run validates that the project can be
            # installed and that its entry point metadata resolves locally.
            result = run_documented(
                command,
                timeout=180,
                extra_args=["--dry-run", "--no-deps"],
            )
            assert result.returncode == 0, tail(combined_output(result))


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestDocumentedFullSuiteCommand:
    def test_should_document_the_full_suite_command(self) -> None:
        assert FULL_SUITE_COMMAND in normalized_text()

    def test_full_suite_command_should_exit_successfully(self) -> None:
        result = run_documented(FULL_SUITE_COMMAND, timeout=180)
        assert result.returncode == 0, (
            "Documented full test command failed:\n"
            + tail(combined_output(result))
        )


class TestDocumentedSingleFileExample:
    def test_should_document_a_concrete_single_file_pytest_example(self) -> None:
        command = require_command("pytest", "tests/", exclude=("-m",))
        match = re.search(r"(tests/[\w./-]+\.py)", command)
        assert match is not None, f"Example names no concrete test file: {command}"
        assert (REPO_ROOT / match.group(1)).is_file(), command

    def test_single_file_example_should_run_successfully(self) -> None:
        command = require_command("pytest", "tests/", exclude=("-m",))
        result = run_documented(command, timeout=180)
        assert result.returncode == 0, tail(combined_output(result))


class TestDocumentedIntegrationExample:
    def test_should_document_an_integration_marker_example(self) -> None:
        command = require_command("pytest", "-m integration")
        assert "pytest" in command

    def test_integration_marker_example_should_run_successfully(self) -> None:
        command = require_command("pytest", "-m integration")
        result = run_documented(command, timeout=180)
        assert result.returncode == 0, tail(combined_output(result))


# ---------------------------------------------------------------------------
# Lint / format / type-check
# ---------------------------------------------------------------------------


def check_commands() -> dict[str, str]:
    """Return the documented ruff/black/mypy commands, all scoped to src/."""
    return {
        "ruff": require_command("ruff", "src/", "check", exclude=("--fix",)),
        "black": require_command("black", "src/"),
        "mypy": require_command("mypy", "src/"),
    }


@pytest.fixture(scope="module")
def check_results() -> dict[str, subprocess.CompletedProcess[str]]:
    commands = check_commands()
    return {
        name: run_documented(command, timeout=240)
        for name, command in commands.items()
    }


class TestDocumentedLintCommands:
    def test_should_document_all_checks_for_src(self) -> None:
        commands = check_commands()
        for name, command in commands.items():
            assert "src/" in command, f"{name} command is not scoped to src/: {command}"

    def test_format_command_should_be_a_non_destructive_check(self) -> None:
        black_command = check_commands()["black"].lower()
        assert "--check" in black_command or "--diff" in black_command, (
            "Documented format command would rewrite files; use black --check"
        )

    def test_ruff_command_should_be_a_valid_invocation(
        self, check_results: dict[str, subprocess.CompletedProcess[str]]
    ) -> None:
        result = check_results["ruff"]
        assert result.returncode in (0, 1), tail(combined_output(result))
        assert "command not found" not in combined_output(result).lower()
        assert "no module named" not in combined_output(result).lower()

    def test_black_check_command_should_be_a_valid_invocation(
        self, check_results: dict[str, subprocess.CompletedProcess[str]]
    ) -> None:
        result = check_results["black"]
        assert result.returncode in (0, 1), tail(combined_output(result))
        assert "command not found" not in combined_output(result).lower()
        assert "no module named" not in combined_output(result).lower()

    def test_mypy_command_should_be_a_valid_invocation(
        self, check_results: dict[str, subprocess.CompletedProcess[str]]
    ) -> None:
        result = check_results["mypy"]
        assert result.returncode in (0, 1), tail(combined_output(result))
        assert "command not found" not in combined_output(result).lower()
        assert "no module named" not in combined_output(result).lower()

    def test_failing_checks_should_be_clearly_noted_as_pre_existing(
        self, check_results: dict[str, subprocess.CompletedProcess[str]]
    ) -> None:
        failing = [
            name for name, result in check_results.items() if result.returncode != 0
        ]
        if not failing:
            return
        assert re.search(
            r"pre-existing|known (?:issue|finding)|currently (?:reports|fails)",
            agents_md_text(),
            re.IGNORECASE,
        ), (
            f"{failing} report findings but AGENTS.md does not note them as "
            "pre-existing/known"
        )
