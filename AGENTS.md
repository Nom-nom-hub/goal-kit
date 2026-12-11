# Agent Development Guide for Goal Kit

## Build/Lint/Test Commands

### Build Commands

- **Build package**: `uv build`
- **Install locally**: `uv tool install --from . goalkit`

### Test Commands

Tests live in `tests/` and are configured by `pytest.ini`, which defines the
`unit`, `integration`, `slow`, `shell`, and `cross_platform` markers.

- **Run all tests**: `uv run --with pytest --with pytest-cov pytest -q`
- **Run single test file**: `uv run --with pytest --with pytest-cov pytest -q tests/test_sample.py`
- **Run integration tests**: `uv run --with pytest --with pytest-cov pytest -q -m integration`
- **Run unit tests**: `uv run --with pytest --with pytest-cov pytest -q -m unit`

### Lint/Format Commands

These checks are scoped to `src/` and are run through `uv` so no global tool
install is required. They currently report pre-existing findings (black would
reformat files, ruff reports lint errors, and mypy reports type errors); use
the fix command below to apply the safe fixes.

- **Format check**: `uv run --with black black --check src/`
- **Lint code**: `uv run --with ruff ruff check src/`
- **Type check**: `uv run --with mypy mypy src/`
- **Fix lint issues**: `uv run --with ruff ruff check --fix src/`

## Architecture & Codebase Structure

### Core Components

- **CLI Framework**: `src/goalkit/__init__.py` - Main Typer-based CLI with agent initialization
- **Command Modules**: `src/goalkit/commands/` - Implementations for status, milestones, metrics, tasks, reporting, dependencies, aggregation, export, analytics, webhooks, prediction, and doctor subcommands
- **Agent Templates**: `templates/` - Agent-specific command templates and configurations
- **Workflow Scripts**: `scripts/bash/` and `scripts/powershell/` - Shell scripts invoked by the agent slash commands
- **Dev Scripts**: `scripts/python/` - Developer utilities (`generate_screenshots.py`, `reviewer.py`)
- **Documentation**: `docs/` - MkDocs documentation with GitHub Pages deployment

### Key Subprojects/Modules

- **Goal Management**: Scripts for creating, validating, and tracking goals
- **Project Analysis**: `src/goalkit/analyzer.py` - ProjectAnalyzer for goal extraction and health scoring (99% coverage, 23 tests)
- **Execution Tracking**: `src/goalkit/execution.py` - ExecutionTracker for milestone tracking and execution metrics (97% coverage, 33 tests)
- **Status Command**: `src/goalkit/commands/status.py` - Project status display with JSON output (100% coverage, 33 tests)
- **Milestones Command**: `src/goalkit/commands/milestones.py` - Milestone progress display with velocity and momentum metrics (99% coverage, 37 tests)
- **Metrics Tracking**: `src/goalkit/metrics.py` - MetricsTracker for custom metric recording and trend analysis (90% coverage, 22 tests)
- **Metrics Command**: `src/goalkit/commands/metrics.py` - Metrics display with filtering and health scoring (90% coverage, 24 tests)
- **Task Management**: `src/goalkit/tasks.py` - TaskTracker for task creation, status tracking, and aggregation (100% coverage, 37 tests)
- **Tasks Command**: `src/goalkit/commands/tasks.py` - Task display with filtering and statistics (95% coverage, 28 tests)
- **Agent Integration**: Support for Claude, Copilot, Gemini, Cursor, and other AI assistants
- **Documentation System**: MkDocs-based documentation with automated deployment

### Internal APIs

- **Agent Configuration API**: `AGENT_CONFIG` dict in `src/goalkit/agents.py` mapping agents to their settings
- **ProjectAnalyzer API**: `ProjectAnalyzer` in `src/goalkit/analyzer.py` with methods for project loading, goal parsing, completion calculation, health scoring, and phase detection
- **ExecutionTracker API**: `ExecutionTracker` in `src/goalkit/execution.py` with methods for milestone tracking, velocity calculation, momentum scoring, and completion estimation
- **Command APIs**: Typer commands in `src/goalkit/commands/` for status, milestones, metrics, tasks, reporting, dependencies, aggregation, export, analytics, webhooks, prediction, and doctor
- **StepTracker**: `StepTracker` in `src/goalkit/helpers.py` for hierarchical progress tracking with Rich console output

### External Dependencies

- **Package Management**: uv (Astral) for Python package management
- **CLI Framework**: Typer for command-line interface
- **Rich Output**: Rich library for terminal formatting and progress displays
- **HTTP Client**: httpx (with SOCKS support) for API interactions
- **Platform Paths**: platformdirs for locating user configuration and cache directories
- **Terminal Input**: readchar for single-key interactive prompts
- **TLS Trust**: truststore for using the operating system trust store
- **Testing**: pytest and pytest-cov (configured in `pytest.ini`)
- **Formatting/Linting/Typing**: black, ruff, and mypy (dev extras)

## Code Style Guidelines

### Python Conventions

- **Imports**: Standard library first, then third-party, then local imports (alphabetical within groups)
- **Type Hints**: Use full type annotations for function parameters and return types
- **Docstrings**: Use triple-quoted docstrings following Google style
- **Naming**: snake_case for functions/variables, PascalCase for classes, UPPER_CASE for constants

### Error Handling

- **Exceptions**: Use specific exception types, avoid bare `except:` clauses
- **Logging**: Use structured logging with appropriate levels (INFO, WARNING, ERROR)
- **Graceful Degradation**: Handle missing tools/commands with informative messages
- **User Communication**: Use Rich panels and colored output for user-facing errors

### Code Structure

- **Functions**: Keep functions focused on single responsibilities, max 50 lines
- **Classes**: Use dataclasses for data structures, separate concerns properly
- **CLI Commands**: Each command should be a separate function with clear help text
- **Configuration**: Use dictionaries for agent/tool configurations with descriptive keys

### Formatting & Style

- **Line Length**: 100 characters maximum
- **Quotes**: Use double quotes for strings, single quotes for character literals
- **Trailing Commas**: Include in multi-line structures for cleaner diffs
- **Whitespace**: Follow PEP 8 spacing conventions

### File Organization

- **CLI Logic**: Keep in main `src/goalkit/__init__.py` file with clear section separation
- **Command Modules**: Subcommands live in `src/goalkit/commands/`, one module per command group
- **Utilities**: Shared helpers in `src/goalkit/helpers.py`
- **Agent-Specific**: Templates and scripts organized by agent type
- **Testing**: Tests use pytest under `tests/` (files named `test_*.py`); run with `uv run --with pytest --with pytest-cov pytest -q`, with coverage configured via pytest-cov in `pytest.ini`
