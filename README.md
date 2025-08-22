# Sentinel

A Python-based Cassandra orchestration tool for managing agents and tasks, with web testing capabilities.

## Quickstart

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the CLI:**
   ```bash
   # Hello command
   python sentinel.py hello
   
   # Web test command
   python sentinel.py webtest rubrics/example-h1.yaml
   ```

3. **Run tests:**
   ```bash
   pytest tests/
   ```

## Project Structure

- `sentinel.py` - Main entry point with Typer CLI
- `src/` - Core package
  - `agent.py` - Base agent class
  - `orchestrator.py` - Agent and task management + Web test orchestration
  - `rubric.py` - Evaluation criteria + Web test rubrics
  - `agents/` - Specialized agents
    - `playwright_agent.py` - Web testing agent
- `rubrics/` - Web test configuration files
- `tests/` - Test suite
- `requirements.txt` - Dependencies

## Features

- **Agent-based architecture** - Extensible agent system
- **Task orchestration** - Coordinate complex workflows
- **Web testing** - Playwright-based web automation
- **Evaluation rubrics** - YAML-based test criteria
- **Rich CLI output** - Beautiful terminal interface
- **Comprehensive testing** - Full test coverage
- **Multiple backends** - Direct Playwright and MCP support (planned)

## CLI Commands

- `hello` - Print hello message
- `webtest RUBRIC_PATH` - Run web tests using specified rubric
  - `--backend direct|mcp` - Choose backend (default: direct)
  - `--run-id RUN` - Specify run identifier (default: run)
- `comprehensive RUBRIC_PATH` - Run comprehensive multi-rule web tests
  - `--backend direct|mcp` - Choose backend (default: direct)
  - `--run-id RUN` - Specify run identifier (default: run)

## Example Usage

```bash
# Run a simple web test
python sentinel.py webtest rubrics/example-h1.yaml

# Run with custom backend and run ID
python sentinel.py webtest rubrics/example-h1.yaml --backend direct --run-id my-test

# Run a comprehensive test with MCP backend
python sentinel.py comprehensive rubrics/comprehensive-test.yaml --backend mcp --run-id my-test

# Test MCP backend functionality
python sentinel.py webtest rubrics/example-h1.yaml --backend mcp
```
