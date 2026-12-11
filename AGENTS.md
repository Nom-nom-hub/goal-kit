# Agent Development Guide for Goal Kit

## Build/Lint/Test Commands

### Build Commands

- **Build package**: `uv build`
- **Install locally**: `uv tool install --from . goalkit`
- **Install globally**: `pip install -e .`

### Test Commands

Tests live in `tests/` and run with pytest, configured by `pytest.ini` (coverage targets `src/goalkit`).

- **Run all tests**: `uv run pytest`
- **Run single test file**: `uv run pytest tests/test_analyzer.py`
- **Run integration tests**: `uv run pytest -m integration`
- **Run slow tests**: `uv run pytest -m slow`

### Lint/Format Commands

Install the dev tools first with `uv sync --extra dev`.

- **Format code**: `uv run black src/ scripts/`
- **Lint code**: `uv run ruff check src/ scripts/`
- **Type check**: `uv run mypy src/ scripts/`
- **Fix lint issues**: `uv run ruff check --fix src/ scripts/`

## Architecture & Codebase Structure

### Core Components

- **CLI Application**: `src/goalkit/__init__.py` - Main Typer-based CLI, including the `init` command, agent selection, template download/extraction, and registration of the subcommands in `src/goalkit/commands/`
- **Command Modules**: `src/goalkit/commands/` - Typer command and command-group modules for status, milestones, metrics, tasks, reporting, dependencies, aggregation, export, analytics, webhooks, prediction, and doctor
- **Project Initialization**: `src/goalkit/project.py` - Creates agent guide/context files and agent-specific directories during `init`
- **Agent Templates**: `templates/` - Markdown templates for goals, vision, strategies, milestones, execution, and commands, plus workflow templates; copied into projects by `init`
- **Shipped Scripts**: `scripts/bash/` and `scripts/powershell/` - Goal workflow scripts copied into a project's `.goalkit/scripts/` at initialization
- **Repository Dev Utilities**: `scripts/python/` - Contains only `generate_screenshots.py` (renders terminal screenshots for the docs) and `reviewer.py` (local change-review helper); these are development tools, not part of the shipped package
- **Generated Project Assets**: `.goalkit/scripts/` and `.goalkit/templates/` - Copies of the shipped scripts and templates that live inside an initialized project, separate from the repository sources above
- **Documentation**: `docs/` - MkDocs documentation site (configured by `docs/mkdocs.yml`) deployed to GitHub Pages

### Key Subprojects/Modules

- **CLI Entry Point**: `src/goalkit/__init__.py` - Typer app and `init` command; wires in the command groups from the commands subpackage
- **Agent Configuration**: `src/goalkit/agents.py` - `Agent` dataclass and `AgentRegistry`, plus the legacy `AGENT_CONFIG` dict
- **Project Analysis**: `src/goalkit/analyzer.py` - `ProjectAnalyzer` for goal parsing, completion calculation, health scoring, and phase detection
- **Execution Tracking**: `src/goalkit/execution.py` - `ExecutionTracker` for milestone tracking, velocity, momentum scoring, and completion estimation
- **Metrics Tracking**: `src/goalkit/metrics.py` - `MetricsTracker` for custom metric recording, trend analysis, and health scoring
- **Task Management**: `src/goalkit/tasks.py` - `TaskTracker` for task creation, status tracking, and aggregate statistics
- **Data Models**: `src/goalkit/models.py` - dataclasses `Project`, `Goal`, `Milestone`, `Task` and the `TaskStatus` enum
- **Project Initialization**: `src/goalkit/project.py` - agent guide/context file creation and project directory setup
- **Helpers**: `src/goalkit/helpers.py` - `StepTracker` plus filesystem, git, and console helper functions
- **Dependencies**: `src/goalkit/dependencies.py` - `DependencyTracker` for task dependencies and critical-path analysis
- **Aggregation**: `src/goalkit/aggregation.py` - `AggregationEngine` for multi-project summaries
- **Analytics**: `src/goalkit/analytics.py` - `AnalyticsEngine` for burndown, velocity, trends, and forecasting
- **Reporting**: `src/goalkit/reporting.py` - `ReportGenerator` for reports and insights
- **Prediction**: `src/goalkit/prediction.py` - `PredictionEngine` for completion forecasts, deadline risk, and scenarios
- **Webhooks**: `src/goalkit/webhooks.py` - `WebhookManager` for registration, signed delivery, and retries
- **Exporters**: `src/goalkit/exporters.py` - `ExportManager` and CSV/JSON/Markdown/text exporters
- **Status Command**: `src/goalkit/commands/status.py` - project status display with formatted text or JSON output
- **Milestones Command**: `src/goalkit/commands/milestones.py` - milestone progress display with velocity and momentum metrics
- **Metrics Command**: `src/goalkit/commands/metrics.py` - metric recording and display with filtering and health scoring
- **Tasks Command**: `src/goalkit/commands/tasks.py` - task display with filtering and statistics
- **Reporting Command**: `src/goalkit/commands/reporting.py` - report and insights command group
- **Dependencies Command**: `src/goalkit/commands/dependencies.py` - dependency and critical-path command group
- **Aggregation Command**: `src/goalkit/commands/aggregation.py` - multi-project command group
- **Analytics Command**: `src/goalkit/commands/analytics.py` - analytics command group
- **Export Command**: `src/goalkit/commands/export.py` - export command group
- **Prediction Command**: `src/goalkit/commands/prediction.py` - forecasting and what-if command group
- **Webhooks Command**: `src/goalkit/commands/webhooks.py` - webhook management command group
- **Doctor Command**: `src/goalkit/commands/doctor.py` - project diagnostics command

### Internal APIs

- **Agent Configuration API**: `AGENT_CONFIG` dict and `AgentRegistry` mapping agent keys to their settings
- **ProjectAnalyzer API**: Methods for project loading, goal parsing, completion calculation, health scoring, and phase detection
- **ExecutionTracker API**: Methods for milestone tracking, velocity calculation, momentum scoring, and completion estimation
- **Status Command API**: Command-line interface for displaying project status with formatted text or JSON output
- **Milestones Command API**: Command-line interface for displaying milestone progress with goal filtering and timeline visualization
- **StepTracker**: Hierarchical progress tracking with Rich console output
- **Template Handling**: `init` downloads the latest release archive from GitHub and extracts it into the project; no in-package template manager module exists

### External Dependencies

- **Package Management**: uv (Astral) for Python package management
- **CLI Framework**: Typer for command-line interface
- **Rich Output**: Rich library for terminal formatting and progress displays
- **HTTP Client**: httpx for API interactions with GitHub releases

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

- **CLI Logic**: Keep in the main `src/goalkit/__init__.py` file with clear section separation
- **Utilities**: Common functions in separate modules such as `src/goalkit/helpers.py`
- **Commands**: One module per command or command group under `src/goalkit/commands/`
- **Testing**: Pytest tests under `tests/`, configured by `pytest.ini`
