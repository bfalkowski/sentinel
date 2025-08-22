"""
Orchestrator for managing agents and tasks
"""

from typing import List, Dict, Any
from rich.console import Console
from rich.table import Table
from .agent import Agent


class Orchestrator:
    """Manages agents and coordinates task execution"""
    
    def __init__(self):
        self.agents: List[Agent] = []
        self.tasks: List[Dict[str, Any]] = []
        self.console = Console()
    
    def add_agent(self, agent: Agent):
        """Add an agent to the orchestrator"""
        self.agents.append(agent)
        self.console.print(f"[green]Added agent: {agent.name}[/green]")
    
    def remove_agent(self, agent_name: str):
        """Remove an agent by name"""
        self.agents = [a for a in self.agents if a.name != agent_name]
        self.console.print(f"[red]Removed agent: {agent_name}[/red]")
    
    def add_task(self, task: Dict[str, Any]):
        """Add a task to the queue"""
        self.tasks.append(task)
        self.console.print(f"[blue]Added task: {task.get('name', 'Unnamed')}[/blue]")
    
    def get_agents(self) -> List[Agent]:
        """Get all registered agents"""
        return self.agents
    
    def get_tasks(self) -> List[Dict[str, Any]]:
        """Get all pending tasks"""
        return self.tasks
    
    def start(self):
        """Start the orchestrator"""
        self.console.print("[bold green]Starting Sentinel Orchestrator...[/bold green]")
        
        # Display current status
        self._display_status()
        
        self.console.print("[bold green]Orchestrator ready![/bold green]")
    
    def _display_status(self):
        """Display current orchestrator status"""
        # Agents table
        agents_table = Table(title="Registered Agents")
        agents_table.add_column("Name", style="cyan")
        agents_table.add_column("Description", style="magenta")
        agents_table.add_column("Status", style="green")
        
        for agent in self.agents:
            agents_table.add_row(agent.name, agent.description, agent.get_status())
        
        # Tasks table
        tasks_table = Table(title="Pending Tasks")
        tasks_table.add_column("Name", style="cyan")
        tasks_table.add_column("Priority", style="yellow")
        tasks_table.add_column("Status", style="green")
        
        for task in self.tasks:
            tasks_table.add_row(
                task.get('name', 'Unnamed'),
                str(task.get('priority', 'Normal')),
                task.get('status', 'Pending')
            )
        
        self.console.print(agents_table)
        self.console.print(tasks_table)


# --- SENTINEL START ORCHESTRATOR ---
from pathlib import Path
from .agents.playwright_agent import PlaywrightAgent
from .rubric import WebRubric


class WebTestOrchestrator:
    """Web test orchestrator"""
    
    def __init__(self, workdir: str = "reports"):
        self.workdir = Path(workdir)
        self.console = Console()
    
    async def run_webtest(self, rubric_path: str, backend: str = "direct", run_id: str = "run") -> int:
        """Run a web test using the specified rubric"""
        try:
            # Load rubric
            rubric = WebRubric.from_yaml(rubric_path)
            
            # Check if this is a comprehensive test (multiple rules)
            if len(rubric.rules) > 1:
                return await self._run_comprehensive_test(rubric_path, backend, run_id)
            else:
                return await self._run_simple_test(rubric_path, backend, run_id)
            
        except Exception as e:
            self.console.print(f"[red]Error running webtest: {e}[/red]")
            return 1
    
    async def _run_simple_test(self, rubric_path: str, backend: str, run_id: str) -> int:
        """Run a simple single-rule test"""
        try:
            rubric = WebRubric.from_yaml(rubric_path)
            
            # Find h1_text_matches rule
            h1_rule = None
            for rule in rubric.rules:
                if rule.id == "h1_text_matches":
                    h1_rule = rule
                    break
            
            if not h1_rule:
                self.console.print("[red]No h1_text_matches rule found in rubric[/red]")
                return 1
            
            # Run the check
            agent = PlaywrightAgent(backend, str(self.workdir))
            result = await agent.check_h1_text(
                rubric.url, 
                rubric.selectors, 
                h1_rule.expect, 
                run_id
            )
            
            # Evaluate results
            observations = {"h1_text_matches": result.ok}
            score = rubric.evaluate(observations)
            
            # Display results table
            self._display_results_table(rubric, result, score, backend)
            
            return 0 if score["passed"] else 1
            
        except Exception as e:
            self.console.print(f"[red]Error running simple test: {e}[/red]")
            return 1
    
    async def _run_comprehensive_test(self, rubric_path: str, backend: str, run_id: str) -> int:
        """Run a comprehensive multi-rule test"""
        try:
            rubric = WebRubric.from_yaml(rubric_path)
            
            # Run comprehensive test
            agent = PlaywrightAgent(backend, str(self.workdir))
            results = await agent.run_comprehensive_test(rubric_path, run_id)
            
            if "error" in results:
                self.console.print(f"[red]Error in comprehensive test: {results['error'].note}[/red]")
                return 1
            
            # Evaluate results
            observations = {rule_id: result.ok for rule_id, result in results.items()}
            score = rubric.evaluate(observations)
            
            # Display comprehensive results
            self._display_comprehensive_results(rubric, results, score, backend)
            
            return 0 if score["passed"] else 1
            
        except Exception as e:
            self.console.print(f"[red]Error running comprehensive test: {e}[/red]")
            return 1
    
    def _display_results_table(self, rubric: WebRubric, result, score: dict, backend: str):
        """Display results in a Rich table"""
        from rich.table import Table
        
        table = Table(title="Web Test Results")
        table.add_column("Field", style="cyan")
        table.add_column("Value", style="magenta")
        
        table.add_row("URL", rubric.url)
        table.add_row("Observed H1", result.observed)
        table.add_row("Expected H1", next((r.expect for r in rubric.rules if r.id == "h1_text_matches"), "N/A"))
        table.add_row("Screenshot", result.screenshot_path or "N/A")
        table.add_row("Backend", backend)
        table.add_row("Pass Rate", f"{score['pass_rate']:.2%}")
        table.add_row("Grade", score['letter_grade'])
        table.add_row("Passed", "✅" if score["passed"] else "❌")
        
        self.console.print(table)
    
    def _display_comprehensive_results(self, rubric: WebRubric, results: dict, score: dict, backend: str):
        """Display comprehensive test results in Rich tables"""
        from rich.table import Table
        
        # Summary table
        summary_table = Table(title="Comprehensive Web Test Summary")
        summary_table.add_column("Field", style="cyan")
        summary_table.add_column("Value", style="magenta")
        
        summary_table.add_row("URL", rubric.url)
        summary_table.add_row("Backend", backend)
        summary_table.add_row("Total Rules", str(len(rubric.rules)))
        summary_table.add_row("Pass Rate", f"{score['pass_rate']:.2%}")
        summary_table.add_row("Grade", score['letter_grade'])
        summary_table.add_row("Passed", "✅" if score["passed"] else "❌")
        
        self.console.print(summary_table)
        
        # Detailed results table
        details_table = Table(title="Detailed Test Results")
        details_table.add_column("Rule ID", style="cyan")
        details_table.add_column("Expected", style="yellow")
        details_table.add_column("Observed", style="green")
        details_table.add_column("Status", style="blue")
        details_table.add_column("Screenshot", style="magenta")
        details_table.add_column("Note", style="white")
        
        for rule in rubric.rules:
            result = results.get(rule.id)
            if result:
                status = "✅ PASS" if result.ok else "❌ FAIL"
                screenshot = result.screenshot_path or "N/A"
                details_table.add_row(
                    rule.id,
                    rule.expect,
                    result.observed,
                    status,
                    screenshot,
                    result.note
                )
        
        self.console.print(details_table)
# --- SENTINEL END ORCHESTRATOR ---
