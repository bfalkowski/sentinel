"""
Base agent class for the Sentinel orchestration system
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from rich.console import Console


class Agent(ABC):
    """Base class for all agents in the system"""
    
    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self.console = Console()
        self.status = "idle"
    
    @abstractmethod
    def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a task and return results"""
        pass
    
    def get_status(self) -> str:
        """Get current agent status"""
        return self.status
    
    def set_status(self, status: str):
        """Set agent status"""
        self.status = status
        self.console.print(f"[{self.name}] Status: {status}")
    
    def __str__(self) -> str:
        return f"Agent({self.name})"
    
    def __repr__(self) -> str:
        return f"Agent(name='{self.name}', description='{self.description}')"
