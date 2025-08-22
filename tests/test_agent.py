"""
Tests for the Agent base class
"""

import pytest
from src.agent import Agent


class MockAgent(Agent):
    """Mock agent for testing"""
    
    def execute(self, task):
        return {"status": "completed", "result": "test"}


class TestAgent:
    """Test cases for Agent class"""
    
    def test_agent_creation(self):
        """Test agent creation with name and description"""
        agent = MockAgent("test_agent", "Test agent description")
        assert agent.name == "test_agent"
        assert agent.description == "Test agent description"
        assert agent.status == "idle"
    
    def test_agent_status_management(self):
        """Test agent status setting and getting"""
        agent = MockAgent("test_agent")
        assert agent.get_status() == "idle"
        
        agent.set_status("running")
        assert agent.get_status() == "running"
    
    def test_agent_string_representation(self):
        """Test agent string and repr methods"""
        agent = MockAgent("test_agent", "Test description")
        
        assert str(agent) == "Agent(test_agent)"
        assert repr(agent) == "Agent(name='test_agent', description='Test description')"
    
    def test_agent_execute_abstract_method(self):
        """Test that execute method is properly implemented"""
        agent = MockAgent("test_agent")
        result = agent.execute({"task": "test"})
        
        assert result["status"] == "completed"
        assert result["result"] == "test"
