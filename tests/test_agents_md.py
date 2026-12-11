"""Tests keeping AGENTS.md in sync with the current repository layout.

These tests treat AGENTS.md as the public developer contract. They fail when
the document points at packages, scripts, or capabilities that do not exist.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
AGENTS_MD = PROJECT_ROOT / "AGENTS.md"

_BACKTICK_SPAN = re.compile(r"`([^`]+)`")
_CAPABILITY_NAME = re.compile(
    r"\b[A-Z][A-Za-z0-9]*(?:Tracker|Analyzer|Manager|Generator|Engine|"
    r"Exporter|Registry|Config|Agent|Stats|Record)\b"
)


@pytest.fixture(scope="module")
def agents_text() -> str:
    """Return the contents of the developer guide."""
    assert AGENTS_MD.is_file(), "AGENTS.md is missing from the repository root"
    return AGENTS_MD.read_text(encoding="utf-8")


def _section(text: str, heading: str) -> str:
    """Return the body of a markdown section, stopping at the next heading."""
    match = re.search(rf"^{re.escape(heading)}\s*$", text, re.MULTILINE)
    assert match, f"AGENTS.md is missing required section {heading!r}"
    start = match.end()
    next_heading = re.search(r"^#{1,6}\s", text[start:], re.MULTILINE)
    end = start + next_heading.start() if next_heading else len(text)
    return text[start:end]


def _code_spans(text: str) -> list[str]:
    """Return the contents of every inline-code span in *text*."""
    return _BACKTICK_SPAN.findall(text)


def _lines_containing(text: str, needle: str) -> list[str]:
    """Return non-empty lines that mention *needle*."""
    return [line.strip() for line in text.splitlines() if needle in line]


def _repo_path(token: str) -> Path:
    """Resolve a documented repository path and assert it exists."""
    cleaned = token.strip().rstrip("/")
    path = PROJECT_ROOT / cleaned
    assert path.exists(), f"AGENTS.md references missing repository path: {token!r}"
    return path


def _module_like_paths(text: str) -> list[str]:
    """Return backticked repository paths that are not commands or placeholders."""
    paths = []
    for span in _code_spans(text):
        token = span.strip()
        if (
            token.startswith(("src/", "scripts/", "templates/", "docs/"))
            and " " not in token
        ):
            paths.append(token)
    return paths


class TestDebugTestRemoved:
    """The stray debug script must not remain at the repository root."""

    def test_should_not_have_root_debug_test_script(self) -> None:
        assert not (
            PROJECT_ROOT / "debug_test.py"
        ).exists(), "debug_test.py still exists at the repository root"


class TestNoStalePackageReferences:
    """The guide must use the real package name and real scripts."""

    def test_should_not_reference_goalkeeper_cli_package(
        self, agents_text: str
    ) -> None:
        assert (
            "goalkeeper_cli" not in agents_text
        ), "AGENTS.md still references src/goalkeeper_cli"

    def test_should_not_reference_removed_optimization_tester(
        self, agents_text: str
    ) -> None:
        assert "scripts/python/optimization_tester.py" not in agents_text
        assert (
            "optimization_tester" not in agents_text
        ), "AGENTS.md still documents the removed optimization tester"


class TestCoreComponents:
    """Core Components must describe the actual package directories."""

    def test_should_name_src_goalkit_init_as_typer_cli(self, agents_text: str) -> None:
        core = _section(agents_text, "### Core Components")

        assert (
            "src/goalkit/__init__.py" in core
        ), "Core Components does not name src/goalkit/__init__.py as the CLI entry point"
        cli_line = next(
            (line for line in _lines_containing(core, "src/goalkit/__init__.py")),
            "",
        )
        assert (
            "typer" in cli_line.lower()
        ), "Core Components does not describe src/goalkit/__init__.py as Typer-based"

        init_source = _repo_path("src/goalkit/__init__.py").read_text(encoding="utf-8")
        assert (
            "typer.Typer(" in init_source
        ), "src/goalkit/__init__.py no longer defines a Typer application"

    def test_should_describe_templates_directory_that_exists(
        self, agents_text: str
    ) -> None:
        core = _section(agents_text, "### Core Components")
        lines = _lines_containing(core, "`templates/`")

        assert lines, "Core Components does not describe the templates/ directory"
        assert any(
            "template" in line.lower() for line in lines
        ), "templates/ is not described in terms of templates"
        templates_dir = _repo_path("templates/")
        assert templates_dir.is_dir()
        assert any(templates_dir.iterdir()), "templates/ is empty"

    def test_should_describe_docs_directory_that_exists(self, agents_text: str) -> None:
        core = _section(agents_text, "### Core Components")
        lines = _lines_containing(core, "`docs/`")

        assert lines, "Core Components does not describe the docs/ directory"
        assert any(
            "mkdocs" in line.lower() or "documentation" in line.lower()
            for line in lines
        ), "docs/ is not described as documentation"
        docs_dir = _repo_path("docs/")
        assert docs_dir.is_dir()
        assert (
            docs_dir / "mkdocs.yml"
        ).is_file(), "docs/ no longer has an MkDocs config"


class TestPythonScriptsDescription:
    """scripts/python/ must be described by its real development scripts."""

    def test_should_describe_scripts_python_with_its_real_scripts(
        self, agents_text: str
    ) -> None:
        lines = _lines_containing(agents_text, "scripts/python/")
        assert lines, "AGENTS.md does not describe scripts/python/"

        combined = "\n".join(lines)
        assert (
            "generate_screenshots.py" in combined
        ), "scripts/python/ description omits generate_screenshots.py"
        assert (
            "reviewer.py" in combined
        ), "scripts/python/ description omits reviewer.py"

    def test_should_not_describe_other_python_files_in_scripts_python(
        self, agents_text: str
    ) -> None:
        combined = "\n".join(_lines_containing(agents_text, "scripts/python/"))
        documented = set(re.findall(r"([A-Za-z0-9_]+\.py)", combined))

        assert documented <= {"generate_screenshots.py", "reviewer.py"}, (
            "AGENTS.md describes scripts that are not in scripts/python/: "
            f"{sorted(documented - {'generate_screenshots.py', 'reviewer.py'})}"
        )

    def test_scripts_python_directory_should_contain_only_those_scripts(self) -> None:
        scripts_python = PROJECT_ROOT / "scripts" / "python"
        assert scripts_python.is_dir()

        python_files = sorted(
            path.name
            for path in scripts_python.iterdir()
            if path.is_file() and path.suffix == ".py"
        )
        assert python_files == ["generate_screenshots.py", "reviewer.py"]


class TestKeyModulePaths:
    """Every module path under Key Subprojects/Modules must exist."""

    def test_should_only_list_existing_module_paths(self, agents_text: str) -> None:
        modules = _section(agents_text, "### Key Subprojects/Modules")
        paths = _module_like_paths(modules)

        assert paths, "Key Subprojects/Modules does not list any module paths"
        for token in paths:
            _repo_path(token)

    def test_should_list_python_module_files_not_missing_directories(
        self, agents_text: str
    ) -> None:
        modules = _section(agents_text, "### Key Subprojects/Modules")

        for token in _module_like_paths(modules):
            path = _repo_path(token)
            if token.startswith("src/"):
                assert path.is_file(), f"Documented module is not a file: {token}"
                assert (
                    path.suffix == ".py"
                ), f"Documented module is not a Python module: {token}"


class TestCapabilityAccuracy:
    """The guide must not attribute capabilities to modules that lack them."""

    def test_should_not_reference_nonexistent_goalkit_templates_module(
        self, agents_text: str
    ) -> None:
        assert (
            "goalkit.templates" not in agents_text
        ), "AGENTS.md references the nonexistent goalkit.templates module"

    def test_should_not_name_template_manager_capability(
        self, agents_text: str
    ) -> None:
        assert (
            "TemplateManager" not in agents_text
        ), "AGENTS.md attributes a TemplateManager to a module that does not provide one"

    def test_should_only_name_capabilities_its_module_defines(
        self, agents_text: str
    ) -> None:
        modules = _section(agents_text, "### Key Subprojects/Modules")

        for line in modules.splitlines():
            module_paths = [
                span for span in _code_spans(line) if span.strip().startswith("src/")
            ]
            if not module_paths:
                continue

            for module_path in module_paths:
                module_file = _repo_path(module_path)
                source = module_file.read_text(encoding="utf-8")
                for capability in _CAPABILITY_NAME.findall(line):
                    assert capability in source, (
                        f"{module_path} does not provide {capability}, "
                        "which AGENTS.md attributes to it"
                    )


class TestDocumentedCommands:
    """Documented commands should use the tools this repository actually has."""

    def test_test_commands_should_use_pytest(self, agents_text: str) -> None:
        test_commands = _section(agents_text, "### Test Commands")

        assert (
            "pytest" in test_commands.lower()
        ), "AGENTS.md test commands do not use pytest"

    def test_test_commands_should_reference_existing_scripts_and_directories(
        self, agents_text: str
    ) -> None:
        test_commands = _section(agents_text, "### Test Commands")

        for span in _code_spans(test_commands):
            for token in span.split():
                if token.endswith(".py"):
                    _repo_path(token)
                elif token.startswith(("tests/", "src/", "scripts/")):
                    _repo_path(token)

    def test_build_commands_should_name_the_goalkit_entry_point(
        self, agents_text: str
    ) -> None:
        build_commands = _section(agents_text, "### Build Commands")

        assert (
            "goalkit" in build_commands
        ), "AGENTS.md build commands do not reference the goalkit entry point"
        assert (
            "goalkeeper" not in build_commands
        ), "AGENTS.md build commands still use the stale 'goalkeeper' entry point"
