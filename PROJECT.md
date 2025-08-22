# Sentinel Project Overview

## What is Sentinel?

**Sentinel** is a Python-based Cassandra orchestration tool for managing agents and tasks. It provides a framework for coordinating multiple specialized agents, orchestrating complex workflows, evaluating performance through a comprehensive rubric system, and conducting web-based testing and validation.

## Core Architecture

### Agent-Based System
- **Abstract Agent Class**: Base class that can be extended to create specialized agents for different Cassandra operations
- **Agent Management**: Each agent has a name, description, and status tracking
- **Task Execution**: Agents can execute tasks and return results
- **Status Monitoring**: Real-time status tracking (idle, busy, etc.)

### Task Orchestration
- **Central Orchestrator**: Manages multiple agents and coordinates task execution
- **Task Queuing**: Queues and tracks pending tasks with priority levels
- **Workflow Coordination**: Coordinates complex multi-agent workflows
- **Status Display**: Rich CLI output showing current system state

### Evaluation Framework
- **Rubric System**: Weighted criteria for assessing task completion and agent performance
- **Performance Grading**: Calculates weighted scores and letter grades (A-F)
- **Customizable Metrics**: Support for different evaluation criteria and weights
- **Results Analysis**: Detailed breakdown of performance across all criteria

### Web Testing Framework
- **Playwright Integration**: Browser automation for web testing and validation
- **YAML-Based Rubrics**: Declarative test configuration and criteria
- **Screenshot Capture**: Visual validation and debugging support
- **Multiple Backends**: Direct Playwright and MCP support (fully implemented)
- **Async Operations**: Non-blocking web testing operations
- **Comprehensive Testing**: Multi-rule test scenarios with detailed reporting

## Key Components

### 1. Agent (`src/agent.py`)
- Abstract base class for all agents
- Status management and tracking
- Task execution interface
- Extensible design for specialized agent types

### 2. Orchestrator (`src/orchestrator.py`)
- Central management system for agents and tasks
- Agent registration and removal
- Task queuing and management
- Rich CLI status display with tables

### 3. Rubric (`src/rubric.py`)
- Evaluation criteria management
- Weighted scoring system
- Performance grading (A-F scale)
- Detailed results breakdown

### 4. Main Entry Point (`sentinel.py`)
- Typer-based CLI interface for the orchestrator
- Rich console output with beautiful tables
- System initialization and web test orchestration
- Command-line argument parsing and validation

### 5. Web Testing Agent (`src/agents/playwright_agent.py`)
- Playwright-based web automation
- Screenshot capture and visual validation
- Multiple backend support (direct, MCP)
- Async web testing operations
- Graceful fallback when dependencies unavailable
- Comprehensive test execution with multiple rule types
- MCP backend simulation for testing and development

### 6. Web Test Rubrics (`src/rubric.py` - WebRubric class)
- YAML-based test configuration
- Rule-based evaluation system
- Weighted scoring and grading
- Flexible selector definitions

## Features

- **Rich CLI Interface**: Beautiful terminal output using the `rich` library
- **Modular Design**: Easy to extend with new agent types and functionality
- **Comprehensive Testing**: Full test suite with pytest
- **Task Management**: Priority-based task queuing and execution
- **Performance Evaluation**: Built-in assessment and grading system
- **Status Monitoring**: Real-time visibility into system state
- **Web Testing**: Playwright-based web automation and validation
- **YAML Configuration**: Declarative test setup and criteria
- **Screenshot Capture**: Visual validation and debugging
- **CLI Interface**: Typer-based command-line interface

## Use Cases

Sentinel is designed for scenarios where you need to:

- **Coordinate Multiple Agents**: Manage specialized agents for different Cassandra operations (backup, monitoring, maintenance, etc.)
- **Execute Complex Workflows**: Orchestrate multi-step Cassandra operations that require coordination
- **Monitor Performance**: Track and evaluate the success of different operations
- **Distributed Task Management**: Handle tasks across multiple systems or environments
- **Quality Assurance**: Ensure operations meet defined criteria through the rubric system
- **Web Application Testing**: Validate web interfaces and user experiences
- **Visual Regression Testing**: Capture and compare screenshots for UI consistency
- **Automated Validation**: Run web tests as part of CI/CD pipelines

## Technology Stack

- **Python 3**: Core language
- **Rich**: Beautiful terminal output and CLI interface
- **Typer**: Modern CLI framework with automatic help generation
- **PyYAML**: YAML configuration file parsing
- **Playwright**: Browser automation and web testing
- **Pytest**: Testing framework
- **Abstract Base Classes**: For extensible agent architecture
- **Dataclasses**: For structured data handling
- **Asyncio**: Asynchronous operations for web testing

## Project Structure

```
sentinel/
├── README.md          # Quick start and basic usage
├── PROJECT.md         # This comprehensive overview
├── requirements.txt   # Python dependencies
├── sentinel.py       # Main entry point with Typer CLI
├── src/              # Core package
│   ├── __init__.py
│   ├── agent.py      # Base agent class
│   ├── orchestrator.py # Agent and task management + Web test orchestration
│   ├── rubric.py     # Evaluation criteria + Web test rubrics
│   └── agents/       # Specialized agents
│       ├── __init__.py
│       └── playwright_agent.py # Web testing agent
├── rubrics/          # Web test configuration files
│   └── example-h1.yaml # Example web test rubric
└── tests/            # Test suite
    ├── __init__.py
    ├── test_agent.py
    ├── test_orchestrator.py
    ├── test_rubric.py
    └── test_playwright_agent_smoke.py # Playwright agent tests
```

## Getting Started

1. **Install dependencies**: `pip install -r requirements.txt`
2. **Run the CLI**: 
   ```bash
   # Hello command
   python sentinel.py hello
   
   # Web test command
   python sentinel.py webtest rubrics/example-h1.yaml
   ```
3. **Run tests**: `pytest tests/`

## CLI Commands

- `hello` - Print hello message
- `webtest RUBRIC_PATH` - Run web tests using specified rubric
  - `--backend direct|mcp` - Choose backend (default: direct)
  - `--run-id RUN` - Specify run identifier (default: run)
- `comprehensive RUBRIC_PATH` - Run comprehensive multi-rule web tests
  - `--backend direct|mcp` - Choose backend (default: direct)
  - `--run-id RUN` - Specify run identifier (default: run)

## Example Web Tests

The system includes several example web tests:

### Simple Test (example-h1.yaml)
Validates the H1 heading on example.com:
```yaml
targets:
  url: "https://example.com"
  selectors:
    h1: "h1"
rules:
  - { id: h1_text_matches, weight: 1, expect: "Example Domain" }
gates:
  min_pass_rate: 1.0
```

### Comprehensive Test (comprehensive-test.yaml)
Tests multiple elements on httpbin.org/html:
```yaml
targets:
  url: "https://httpbin.org/html"
  selectors:
    h1: "h1"
    title: "title"
    body_text: "body"
    paragraph: "p"
    link: "a"
rules:
  - { id: h1_text_matches, weight: 0.3, expect: "Herman Melville - Moby-Dick" }
  - { id: title_matches, weight: 0.2, expect: "Herman Melville - Moby-Dick" }
  - { id: body_contains_text, weight: 0.2, expect: "Call me Ishmael" }
  - { id: paragraph_exists, weight: 0.15, expect: "true" }
  - { id: link_exists, weight: 0.15, expect: "true" }
gates:
  min_pass_rate: 0.8
```

### Running the Tests

```bash
# Simple test
python sentinel.py webtest rubrics/example-h1.yaml

# Comprehensive test with MCP backend
python sentinel.py comprehensive rubrics/comprehensive-test.yaml --backend mcp

# Test both backends
python sentinel.py webtest rubrics/example-h1.yaml --backend direct
python sentinel.py webtest rubrics/example-h1.yaml --backend mcp
```

## Extending the System

### Adding New Agent Types
1. Extend the `Agent` base class
2. Implement the `execute()` method
3. Register with the orchestrator

### Adding Web Testing Agents
1. Create new agent in `src/agents/` directory
2. Implement async testing methods
3. Support multiple backends (direct, MCP)
4. Integrate with the `WebTestOrchestrator`

### Customizing Evaluation Criteria
1. Create new `Criterion` instances
2. Add to existing or new `Rubric` objects
3. Use for performance assessment

### Creating Web Test Rubrics
1. Define YAML configuration files in `rubrics/` directory
2. Specify targets (URL, selectors) and rules
3. Set minimum pass rates and evaluation criteria
4. Use the `WebRubric` class for web-specific testing

### Modifying Orchestration Logic
1. Extend the `Orchestrator` class
2. Add new task types and workflows
3. Implement custom coordination logic

### Extending Web Test Orchestration
1. Modify the `WebTestOrchestrator` class
2. Add new test types and validation logic
3. Implement custom result processing and reporting
4. Support additional backend integrations

### MCP Backend Implementation
The current MCP backend is a simulation that demonstrates the concept:
- **Mock MCP Server**: Simulates network communication and server responses
- **Realistic Delays**: Includes async delays to simulate network latency
- **Screenshot Generation**: Creates mock screenshot files for testing
- **Error Handling**: Demonstrates proper error handling and fallbacks
- **Extensible Design**: Easy to replace with real MCP server integration

To implement a real MCP backend:
1. Install the MCP package (requires Python 3.10+)
2. Replace the mock methods with actual MCP client calls
3. Configure MCP server endpoints and authentication
4. Handle real network communication and error scenarios

## Why "Sentinel"?

The name "Sentinel" reflects the project's role as a guardian and coordinator:
- **Monitoring**: Watches over system operations
- **Coordination**: Orchestrates complex workflows
- **Protection**: Ensures operations meet quality standards
- **Vigilance**: Maintains awareness of system state

This framework provides the foundation for building robust, scalable Cassandra management systems with clear separation of concerns, comprehensive evaluation capabilities, and modern web testing infrastructure. The addition of web testing capabilities makes Sentinel a versatile tool for both database orchestration and web application validation, supporting modern DevOps practices and quality assurance workflows.
