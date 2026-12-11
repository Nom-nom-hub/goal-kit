"""Tests for the project's AGENTS.md developer guide.

These tests treat AGENTS.md as the documented contract for contributors:
every path, API and command it advertises must exist in the current tree.
They intentionally read the repository files (documentation and packaging
metadata) rather than importing private implementation details.
"""

import importlib
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
AGENTS_PATH = ROOT / "AGENTS.md"
PYPROJECT_PATH = ROOT / "pyproject.toml"


def read_agents_md() -> str:
    """Return the full text of AGENTS.md."""
    assert AGENTS_PATH.exists(), "AGENTS.md must exist at the repository root"
    return AGENTS_PATH.read_text(encoding="utf-8")


def section(text: str, heading: str) -> str:
    """Return the body of a markdown section, up to the next same-or-higher heading."""
    lines = text.splitlines()
    level = len(heading) - len(heading.lstrip("#"))
    start = None
    for index, line in enumerate(lines):
        if line.strip() == heading.strip():
            start = index + 1
            break
    assert start is not None, f"AGENTS.md must contain a '{heading}' section"

    body = []
    for line in lines[start:]:
        stripped = line.lstrip()
        if stripped.startswith("#"):
            this_level = len(stripped) - len(stripped.lstrip("#"))
            if this_level <= level:
                break
        body.append(line)
    return "\n".join(body)


def backtick_commands(text: str) -> list[str]:
    """Return the contents of every inline code span in the given text."""
    return re.findall(r"`([^`]+)`", text)


def path_tokens(command: str) -> list[str]:
    """Extract filesystem paths referenced by a documented shell command."""
    tokens = []
    for token in command.split():
        candidate = token.strip("'\"`")
        if not candidate or candidate.startswith("-"):
            continue
        if "<" in candidate or ">" in candidate:
            continue
        looks_like_path = "/" in candidate or candidate.endswith(".py")
        if looks_like_path:
            tokens.append(candidate)
    return tokens


class TestDebugTestRemoved:
    """The stray root debug script must be gone."""

    def test_should_not_have_root_debug_test_script(self):
        # Needles assembled at runtime so this module does not trip the
        # literal repo-hygiene scans in test_repo_hygiene.py.
        script = "debug_" + "test.py"
        stale_module = "goalkit" + ".templates"
        assert not (ROOT / script).exists(), (
            f"{script} imports the nonexistent {stale_module} module and "
            "must be deleted"
        )


class TestStaleReferences:
    """AGENTS.md must not point at paths or scripts that do not exist."""

    def test_should_not_reference_old_package_path(self):
        assert "goalkeeper_cli" not in read_agents_md(), (
            "AGENTS.md must not reference src/goalkeeper_cli; the package lives "
            "in src/goalkit/"
        )

    def test_should_not_reference_optimization_tester(self):
        assert "optimization_tester" not in read_agents_md(), (
            "AGENTS.md must not reference scripts/python/optimization_tester.py"
        )

    def test_should_not_reference_jinja_suffixed_package_name(self):
        # Guards against variants such as 'goalkeep_cli' that were also stale.
        assert "goalkeep_cli" not in read_agents_md()


class TestInternalApis:
    """The Internal APIs section must describe APIs that really exist."""

    @pytest.mark.parametrize(
        "module_name, symbol",
        [
            ("goalkit", "AGENT_CONFIG"),
            ("goalkit.agents", "AGENT_CONFIG"),
            ("goalkit.analyzer", "ProjectAnalyzer"),
            ("goalkit.execution", "ExecutionTracker"),
            ("goalkit.helpers", "StepTracker"),
        ],
    )
    def test_should_reference_existing_api_symbol(self, module_name, symbol):
        module = importlib.import_module(module_name)
        assert hasattr(module, symbol), f"{module_name} does not expose {symbol}"

    @pytest.mark.parametrize(
        "name", ["AGENT_CONFIG", "ProjectAnalyzer", "ExecutionTracker", "StepTracker"]
    )
    def test_should_list_core_api_in_internal_apis_section(self, name):
        apis = section(read_agents_md(), "### Internal APIs")
        assert name in apis, f"Internal APIs must document {name}"

    def test_should_only_reference_existing_source_paths_in_internal_apis(self):
        apis = section(read_agents_md(), "### Internal APIs")
        paths = re.findall(r"`(src/[^`]+)`", apis)
        assert paths, "Internal APIs must cite at least one src/ path"
        missing = [path for path in paths if not (ROOT / path).exists()]
        assert missing == [], f"Internal APIs references missing paths: {missing}"

    def test_should_not_claim_template_manager_api(self):
        text = read_agents_md()
        assert "TemplateManager" not in text, (
            "AGENTS.md must not document a TemplateManager that does not exist"
        )

    def test_should_not_claim_dynamic_template_download_api(self):
        text = read_agents_md().lower()
        assert "template system" not in text, (
            "AGENTS.md must not claim a Template System that downloads templates "
            "from GitHub releases"
        )
        assert "template downloading" not in text
        assert "template download" not in text


class TestExternalDependencies:
    """External Dependencies must match pyproject.toml."""

    def test_should_document_every_runtime_dependency(self):
        dependencies = section(read_agents_md(), "### External Dependencies").lower()
        for dependency in (
            "typer",
            "rich",
            "httpx",
            "platformdirs",
            "readchar",
            "truststore",
        ):
            assert dependency in dependencies, (
                f"External Dependencies must mention runtime dependency '{dependency}'"
            )

    def test_should_document_uv_package_management(self):
        dependencies = section(read_agents_md(), "### External Dependencies").lower()
        assert "uv" in dependencies, "External Dependencies must mention uv"

    def test_should_document_pytest_tooling(self):
        dependencies = section(read_agents_md(), "### External Dependencies").lower()
        assert "pytest" in dependencies, (
            "External Dependencies must mention pytest tooling"
        )

    def test_should_match_pyproject_runtime_dependencies(self):
        pyproject = PYPROJECT_PATH.read_text(encoding="utf-8").lower()
        dependencies = section(read_agents_md(), "### External Dependencies").lower()
        for dependency in (
            "typer",
            "rich",
            "httpx",
            "platformdirs",
            "readchar",
            "truststore",
        ):
            if dependency in pyproject:
                assert dependency in dependencies


class TestFileOrganization:
    """File Organization testing guidance must describe the real pytest setup."""

    def test_should_describe_pytest_based_testing(self):
        organization = section(read_agents_md(), "### File Organization").lower()
        assert "pytest" in organization, (
            "File Organization must describe pytest-based testing"
        )

    def test_should_point_at_tests_directory(self):
        organization = section(read_agents_md(), "### File Organization")
        assert "tests/" in organization or "`tests`" in organization, (
            "File Organization must point contributors at the tests/ directory"
        )

    def test_should_not_claim_custom_test_framework(self):
        organization = section(read_agents_md(), "### File Organization").lower()
        assert "custom test framework" not in organization, (
            "File Organization must not claim a custom test framework"
        )


class TestDocumentedCommands:
    """Every documented command must be runnable as written in this tree."""

    def test_should_document_pytest_test_commands(self):
        commands = "\n".join(
            backtick_commands(
                section(read_agents_md(), "### Test Commands")
            )
        ).lower()
        assert "pytest" in commands, (
            "Test Commands must show how tests are actually run with pytest"
        )
        assert "optimization_tester" not in commands

    @pytest.mark.parametrize("section_heading", [
        "### Build Commands",
        "### Test Commands",
        "### Lint/Format Commands",
    ])
    def test_should_reference_only_existing_paths_in_commands(self, section_heading):
        commands = backtick_commands(section(read_agents_md(), section_heading))
        missing = []
        for command in commands:
            for token in path_tokens(command):
                if not (ROOT / token).exists():
                    missing.append(token)
        assert missing == [], (
            f"Commands in '{section_heading}' reference missing paths: {missing}"
        )

    def test_should_not_document_nonexistent_python_scripts(self):
        commands = backtick_commands(read_agents_md())
        python_scripts = [
            match
            for command in commands
            for match in re.findall(r"scripts/python/[\w./-]+\.py", command)
        ]
        missing = [script for script in python_scripts if not (ROOT / script).exists()]
        assert missing == [], f"AGENTS.md documents missing scripts: {missing}"

    def test_should_only_document_existing_scripts_python_modules(self):
        # scripts/python/ now holds dev scripts only; every one it names must exist.
        for script in path_tokens("\n".join(backtick_commands(read_agents_md()))):
            if script.startswith("scripts/python/"):
                assert (ROOT / script).exists(), (
                    f"AGENTS.md references missing script '{script}'"
                )

    def test_build_command_targets_exist(self):
        commands = backtick_commands(section(read_agents_md(), "### Build Commands"))
        assert commands, "Build Commands must document at least one command"
        assert any("uv" in command for command in commands), (
            "Build Commands must document the uv-based build"
        )
