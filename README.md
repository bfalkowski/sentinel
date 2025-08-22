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
- **Multiple backends** - Direct Playwright and MCP support (fully implemented)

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

## Using the MCP Backend

The MCP (Model Context Protocol) backend provides real browser automation through a Playwright MCP server.

### Prerequisites

1. **Node.js and npm** (for running the MCP server)
2. **Python 3.11+** (for MCP SDK compatibility)
3. **MCP dependencies**: `pip install mcp pydantic`

### Setup

1. **Install Node.js dependencies:**
   ```bash
   npm install -g @playwright/mcp
   ```

2. **Verify MCP server availability:**
   ```bash
   npx @playwright/mcp --version
   ```

3. **Configure MCP settings** in `mcp.config.json`:
   ```json
   {
     "mcpServers": {
       "playwright": {
         "command": "npx",
         "args": ["@playwright/mcp", "--headless", "--output-dir", "./reports/mcp"],
         "env": {"BROWSER_HEADLESS": "true"},
         "autoStart": true
       }
     }
   }
   ```

### Usage

#### Option 1: Auto-start (Recommended)
The MCP server will automatically start when you use `--backend mcp`:

```bash
# Simple test with auto-start
python sentinel.py webtest rubrics/example-h1.yaml --backend mcp --run-id auto-mcp

# Comprehensive test with auto-start
python sentinel.py comprehensive rubrics/comprehensive-test.yaml --backend mcp --run-id auto-comprehensive
```

#### Option 2: Manual server management
Start the MCP server in one terminal:
```bash
npx @playwright/mcp --headless --output-dir ./reports/mcp
```

Then run Sentinel in another terminal:
```bash
python sentinel.py webtest rubrics/example-h1.yaml --backend mcp --run-id manual-mcp
```

### Features

- **Auto-start capability** - Server starts automatically when needed
- **Intelligent tool mapping** - Automatically maps logical tool names to actual MCP server tools
- **Fuzzy matching** - Suggests similar tool names if exact matches aren't found
- **Robust error handling** - Clear error messages with available tool suggestions
- **Async context management** - Proper cleanup and resource management
- **Real browser automation** - Actual web page interaction and screenshot capture

### Troubleshooting

#### Common Issues

1. **"MCP SDK not available"**
   ```bash
   pip install mcp pydantic
   ```

2. **"Tool not found" errors**
   - Check `mcp.config.json` tool mappings
   - Verify MCP server is running: `ps aux | grep "@playwright/mcp"`
   - Check available tools: The error message will list all available tools

3. **Connection failures**
   - Ensure Node.js is installed: `node --version`
   - Verify MCP server package: `npx @playwright/mcp --version`
   - Check port conflicts in `mcp.config.json`

4. **Screenshot failures**
   - Ensure `./reports/` directory exists and is writable
   - Check MCP server output for errors

#### Debug Mode

Enable verbose logging by setting environment variables:
```bash
export MCP_DEBUG=1
export PLAYWRIGHT_DEBUG=1
python sentinel.py webtest rubrics/example-h1.yaml --backend mcp
```

### Configuration Options

The `mcp.config.json` supports various configuration options:

- **Server management**: Auto-start, manual start, custom commands
- **Tool mapping**: Logical name to actual tool name mapping
- **Fallback strategies**: Multiple tool name aliases
- **Environment variables**: Custom environment for MCP server
- **Output directories**: Custom screenshot and log locations

### Advanced Usage

#### Custom Tool Mappings
Add custom tool mappings in `mcp.config.json`:
```json
{
  "tools": {
    "custom_action": ["my_custom_tool", "alternative_name"]
  }
}
```

#### Multiple MCP Servers
Configure multiple MCP servers for different purposes:
```json
{
  "mcpServers": {
    "playwright": { ... },
    "custom": { ... }
  }
}
```
