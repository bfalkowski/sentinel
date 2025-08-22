#!/usr/bin/env python3
"""
Sentinel - Cassandra orchestration tool
Main entry point for the orchestrator
"""

from rich.console import Console
from rich.panel import Panel
from src.orchestrator import Orchestrator

console = Console()


def main():
    """Main CLI entrypoint"""
    console.print(Panel.fit("Hello, Cassandra orchestration", style="bold blue"))
    
    # Initialize and run the orchestrator
    orchestrator = Orchestrator()
    orchestrator.start()


# --- SENTINEL START CLI ---
import asyncio
import typer
from pathlib import Path

app = typer.Typer()


@app.command()
def hello():
    """Print hello message"""
    typer.echo("Hello, Cassandra orchestration")


@app.command()
def webtest(
    rubric_path: str = typer.Argument(..., help="Path to rubric YAML file"),
    backend: str = typer.Option("direct", "--backend", help="Backend type: direct or mcp"),
    run_id: str = typer.Option("run", "--run-id", help="Run identifier")
):
    """Run a web test via Orchestrator"""
    from src.orchestrator import WebTestOrchestrator
    orchestrator = WebTestOrchestrator()
    exit_code = asyncio.run(orchestrator.run_webtest(rubric_path, backend, run_id))
    raise typer.Exit(exit_code)


@app.command()
def comprehensive(
    rubric_path: str = typer.Argument(..., help="Path to comprehensive rubric YAML file"),
    backend: str = typer.Option("direct", "--backend", help="Backend type: direct or mcp"),
    run_id: str = typer.Option("run", "--run-id", help="Run identifier")
):
    """Run a comprehensive web test with multiple rules"""
    from src.orchestrator import WebTestOrchestrator
    orchestrator = WebTestOrchestrator()
    exit_code = asyncio.run(orchestrator.run_webtest(rubric_path, backend, run_id))
    raise typer.Exit(exit_code)


if __name__ == "__main__":
    app()
# --- SENTINEL END CLI ---
