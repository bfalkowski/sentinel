"""
Evaluation rubric for tasks and agents
"""

from typing import Dict, Any, List
from dataclasses import dataclass
from rich.console import Console


@dataclass
class Criterion:
    """Individual evaluation criterion"""
    name: str
    description: str
    weight: float
    max_score: float = 10.0
    
    def __post_init__(self):
        if self.weight < 0 or self.weight > 1:
            raise ValueError("Weight must be between 0 and 1")


class Rubric:
    """Evaluation rubric for assessing task completion and agent performance"""
    
    def __init__(self, name: str):
        self.name = name
        self.criteria: List[Criterion] = []
        self.console = Console()
    
    def add_criterion(self, criterion: Criterion):
        """Add an evaluation criterion"""
        self.criteria.append(criterion)
        self.console.print(f"[green]Added criterion: {criterion.name}[/green]")
    
    def remove_criterion(self, criterion_name: str):
        """Remove a criterion by name"""
        self.criteria = [c for c in self.criteria if c.name != criterion_name]
        self.console.print(f"[red]Removed criterion: {criterion_name}[/red]")
    
    def evaluate(self, scores: Dict[str, float]) -> Dict[str, Any]:
        """Evaluate performance based on criteria and scores"""
        if not self.criteria:
            return {"error": "No criteria defined"}
        
        total_score = 0
        weighted_score = 0
        max_possible = 0
        
        results = {}
        
        for criterion in self.criteria:
            score = scores.get(criterion.name, 0)
            weighted = score * criterion.weight
            max_possible += criterion.max_score * criterion.weight
            
            results[criterion.name] = {
                "score": score,
                "max_score": criterion.max_score,
                "weight": criterion.weight,
                "weighted_score": weighted
            }
            
            total_score += score
            weighted_score += weighted
        
        # Calculate percentage
        percentage = (weighted_score / max_possible * 100) if max_possible > 0 else 0
        
        return {
            "total_score": total_score,
            "weighted_score": weighted_score,
            "max_possible": max_possible,
            "percentage": percentage,
            "criteria_results": results,
            "grade": self._get_grade(percentage)
        }
    
    def _get_grade(self, percentage: float) -> str:
        """Convert percentage to letter grade"""
        if percentage >= 90:
            return "A"
        elif percentage >= 80:
            return "B"
        elif percentage >= 70:
            return "C"
        elif percentage >= 60:
            return "D"
        else:
            return "F"
    
    def display(self):
        """Display the rubric criteria"""
        from rich.table import Table
        
        table = Table(title=f"Rubric: {self.name}")
        table.add_column("Criterion", style="cyan")
        table.add_column("Description", style="magenta")
        table.add_column("Weight", style="yellow")
        table.add_column("Max Score", style="green")
        
        for criterion in self.criteria:
            table.add_row(
                criterion.name,
                criterion.description,
                f"{criterion.weight:.2f}",
                str(criterion.max_score)
            )
        
        self.console.print(table)


# --- SENTINEL START RUBRIC MODEL ---
from typing import Literal, Dict, List
import yaml
from pathlib import Path


@dataclass
class Rule:
    """Individual evaluation rule"""
    id: str
    weight: float
    expect: str


@dataclass
class WebRubric:
    """Web test evaluation rubric"""
    url: str
    selectors: Dict[str, str]
    rules: List[Rule]
    min_pass_rate: float
    
    @classmethod
    def from_yaml(cls, path: str) -> "Rubric":
        """Load rubric from YAML file"""
        with open(path, 'r') as f:
            data = yaml.safe_load(f)
        
        targets = data.get('targets', {})
        rules_data = data.get('rules', [])
        gates = data.get('gates', {})
        
        rules = [Rule(**rule) for rule in rules_data]
        
        return cls(
            url=targets.get('url', ''),
            selectors=targets.get('selectors', {}),
            rules=rules,
            min_pass_rate=gates.get('min_pass_rate', 1.0)
        )
    
    def evaluate(self, observations: Dict[str, bool]) -> Dict:
        """Evaluate observations and return results"""
        if not self.rules:
            return {"error": "No rules defined"}
        
        total_weight = sum(rule.weight for rule in self.rules)
        achieved_weight = 0
        
        for rule in self.rules:
            if observations.get(rule.id, False):
                achieved_weight += rule.weight
        
        pass_rate = achieved_weight / total_weight if total_weight > 0 else 0
        passed = pass_rate >= self.min_pass_rate
        
        return {
            "pass_rate": pass_rate,
            "total_weight": total_weight,
            "achieved_weight": achieved_weight,
            "passed": passed,
            "letter_grade": self._get_grade(pass_rate)
        }
    
    def _get_grade(self, pass_rate: float) -> str:
        """Convert pass rate to letter grade"""
        if pass_rate >= 0.90:
            return "A"
        elif pass_rate >= 0.80:
            return "B"
        elif pass_rate >= 0.70:
            return "C"
        elif pass_rate >= 0.60:
            return "D"
        else:
            return "F"
# --- SENTINEL END RUBRIC MODEL ---
