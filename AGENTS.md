# Agent Development Guide for Goal Kit

## Build/Lint/Test Commands

### Build Commands

- **Build package**: `uv build`
- **Install locally**: `uv tool install --from . goalkit`
- **Install globally**: `pip install -e .`

### Test Commands

Tests live in `tests/` and run with pytest (installed through the `dev` extra).

- **Run all tests**: `uv run --extra dev pytest`
- **Run single test file**: `uv run --extra dev pytest tests/test_analyzer.py`
- **Run integration tests**: `uv run --extra dev pytest -m integration`
- **Run shell script tests**: `bash tests/test_scripts.sh`

### Lint/Format Commands

- **Format code**: `uv run --extra dev black src/ scripts/`
- **Lint code**: `uv run --extra dev ruff check src/ scripts/`
- **Type check**: `uv run --extra dev mypy src/ scripts/`
- **Fix lint issues**: `uv run --extra dev ruff check --fix src/ scripts/`

## Architecture & Codebase Structure

### Core Components

- **CLI Framework**: `src/goalkit/__init__.py` - Main Typer-based CLI with agent initialization
- **Agent Templates**: `templates/` - Markdown templates copied into `.goalkit/templates/` during init
- **Command Handlers**: `src/goalkit/commands/` - Typer subcommands for status, metrics, milestones, tasks, reporting, and more
- **Automation Scripts**: `scripts/bash/` and `scripts/powershell/` - Agent-internal scripts that create and update `.goalkit/` documents
- **Developer Utilities**: `scripts/python/` - `generate_screenshots.py` (README SVG screenshots) and `reviewer.py` (repository review helper)
- **Documentation**: `docs/` - MkDocs documentation with GitHub Pages deployment

### Key Subprojects/Modules

- **Agent Integration**: `src/goalkit/agents.py` - `AGENT_CONFIG` mapping and agent detection
- **Project Analysis**: `src/goalkit/analyzer.py` - ProjectAnalyzer for goal extraction and health scoring
- **Execution Tracking**: `src/goalkit/execution.py` - ExecutionTracker for milestone tracking and execution metrics
- **Status Command**: `src/goalkit/commands/status.py` - Project status display with JSON output
- **Milestones Command**: `src/goalkit/commands/milestones.py` - Milestone progress display with velocity and momentum metrics
- **Metrics Tracking**: `src/goalkit/metrics.py` - MetricsTracker for custom metric recording and trend analysis
- **Metrics Command**: `src/goalkit/commands/metrics.py` - Metrics display with filtering and health scoring
- **Task Management**: `src/goalkit/tasks.py` - TaskTracker for task creation, status tracking, and aggregation
- **Tasks Command**: `src/goalkit/commands/tasks.py` - Task display with filtering and statistics
- **Aggregation & Analytics**: `src/goalkit/aggregation.py`, `src/goalkit/analytics.py` with matching commands
- **Dependencies**: `src/goalkit/dependencies.py` - Goal dependency graph and validation
- **Prediction**: `src/goalkit/prediction.py` - Completion forecasting
- **Reporting & Export**: `src/goalkit/reporting.py`, `src/goalkit/exporters.py` and their commands
- **Webhooks**: `src/goalkit/webhooks.py` - Event notification integrations
- **Methodology Validation**: Tests under `tests/` cover the Goal-Driven Development processes

### Internal APIs

- **Agent Configuration API**: `AGENT_CONFIG` dict mapping agents to their settings
- **ProjectAnalyzer API**: Analysis class with methods for project loading, goal parsing, completion calculation, health scoring, and phase detection
- **ExecutionTracker API**: Tracker class with methods for milestone tracking, velocity calculation, momentum scoring, and completion estimation
- **Status Command API**: Command-line interface for displaying project status with formatted text or JSON output
- **Milestones Command API**: Command-line interface for displaying milestone progress with goal filtering and timeline visualization
- **StepTracker**: Hierarchical progress tracking with Rich console output
- **Template System**: Copying Markdown templates from `templates/` into `.goalkit/templates/`
- **Validation Framework**: Goal and methodology validation scripts in `scripts/bash/` and `scripts/powershell/`

### External Dependencies

- **Package Management**: uv (Astral) for Python package management
- **CLI Framework**: Typer for command-line interface
- **Rich Output**: Rich library for terminal formatting and progress displays
- **HTTP Client**: httpx for API interactions with GitHub releases
- **Platform Support**: platformdirs, readchar, truststore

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

- **CLI Logic**: Keep in main `__init__.py` file with clear section separation
- **Utilities**: Common functions in separate modules (helpers.py)
- **Agent-Specific**: Templates and scripts organized by agent type
- **Testing**: pytest suite under `tests/` using fixtures from `tests/conftest.py`
