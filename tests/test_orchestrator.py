"""
Tests for the Orchestrator class
"""

import pytest
from src.orchestrator import Orchestrator
from src.agent import Agent


class MockAgent(Agent):
    """Mock agent for testing"""
    
    def execute(self, task):
        return {"status": "completed", "result": "test"}


class TestOrchestrator:
    """Test cases for Orchestrator class"""
    
    def test_orchestrator_creation(self):
        """Test orchestrator creation"""
        orchestrator = Orchestrator()
        assert len(orchestrator.agents) == 0
        assert len(orchestrator.tasks) == 0
    
    def test_add_agent(self):
        """Test adding an agent"""
        orchestrator = Orchestrator()
        agent = MockAgent("test_agent")
        
        orchestrator.add_agent(agent)
        assert len(orchestrator.agents) == 1
        assert orchestrator.agents[0].name == "test_agent"
    
    def test_remove_agent(self):
        """Test removing an agent"""
        orchestrator = Orchestrator()
        agent1 = MockAgent("agent1")
        agent2 = MockAgent("agent2")
        
        orchestrator.add_agent(agent1)
        orchestrator.add_agent(agent2)
        assert len(orchestrator.agents) == 2
        
        orchestrator.remove_agent("agent1")
        assert len(orchestrator.agents) == 1
        assert orchestrator.agents[0].name == "agent2"
    
    def test_add_task(self):
        """Test adding a task"""
        orchestrator = Orchestrator()
        task = {"name": "test_task", "priority": "high"}
        
        orchestrator.add_task(task)
        assert len(orchestrator.tasks) == 1
        assert orchestrator.tasks[0]["name"] == "test_task"
    
    def test_get_agents(self):
        """Test getting all agents"""
        orchestrator = Orchestrator()
        agent = MockAgent("test_agent")
        orchestrator.add_agent(agent)
        
        agents = orchestrator.get_agents()
        assert len(agents) == 1
        assert agents[0].name == "test_agent"
    
    def test_get_tasks(self):
        """Test getting all tasks"""
        orchestrator = Orchestrator()
        task = {"name": "test_task"}
        orchestrator.add_task(task)
        
        tasks = orchestrator.get_tasks()
        assert len(tasks) == 1
        assert tasks[0]["name"] == "test_task"
