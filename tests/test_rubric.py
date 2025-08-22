"""
Tests for the Rubric class
"""

import pytest
from src.rubric import Rubric, Criterion


class TestCriterion:
    """Test cases for Criterion class"""
    
    def test_criterion_creation(self):
        """Test criterion creation"""
        criterion = Criterion("test", "Test criterion", 0.5)
        assert criterion.name == "test"
        assert criterion.description == "Test criterion"
        assert criterion.weight == 0.5
        assert criterion.max_score == 10.0
    
    def test_criterion_weight_validation(self):
        """Test weight validation"""
        with pytest.raises(ValueError):
            Criterion("test", "Test", 1.5)  # Weight > 1
        
        with pytest.raises(ValueError):
            Criterion("test", "Test", -0.1)  # Weight < 0


class TestRubric:
    """Test cases for Rubric class"""
    
    def test_rubric_creation(self):
        """Test rubric creation"""
        rubric = Rubric("test_rubric")
        assert rubric.name == "test_rubric"
        assert len(rubric.criteria) == 0
    
    def test_add_criterion(self):
        """Test adding a criterion"""
        rubric = Rubric("test_rubric")
        criterion = Criterion("test", "Test criterion", 0.5)
        rubric.add_criterion(criterion)
        assert len(rubric.criteria) == 1
        assert rubric.criteria[0].name == "test"
    
    def test_remove_criterion(self):
        """Test removing a criterion"""
        rubric = Rubric("test_rubric")
        criterion1 = Criterion("criterion1", "First", 0.5)
        criterion2 = Criterion("criterion2", "Second", 0.5)
        
        rubric.add_criterion(criterion1)
        rubric.add_criterion(criterion2)
        assert len(rubric.criteria) == 2
        
        rubric.remove_criterion("criterion1")
        assert len(rubric.criteria) == 1
        assert rubric.criteria[0].name == "criterion2"
    
    def test_evaluate_no_criteria(self):
        """Test evaluation with no criteria"""
        rubric = Rubric("test_rubric")
        result = rubric.evaluate({})
        
        assert "error" in result
        assert result["error"] == "No criteria defined"
    
    def test_evaluate_with_criteria(self):
        """Test evaluation with criteria"""
        rubric = Rubric("test_rubric")
        criterion = Criterion("test", "Test criterion", 1.0, max_score=10.0)
        rubric.add_criterion(criterion)
        
        scores = {"test": 8.0}
        result = rubric.evaluate(scores)
        
        assert result["total_score"] == 8.0
        assert result["weighted_score"] == 8.0
        assert result["max_possible"] == 10.0
        assert result["percentage"] == 80.0
        assert result["grade"] == "B"
    
    def test_grade_calculation(self):
        """Test grade calculation"""
        rubric = Rubric("test_rubric")
        
        assert rubric._get_grade(95) == "A"
        assert rubric._get_grade(85) == "B"
        assert rubric._get_grade(75) == "C"
        assert rubric._get_grade(65) == "D"
        assert rubric._get_grade(55) == "F"


# --- SENTINEL START RUBRIC MODEL TESTS ---
from src.rubric import Rule, WebRubric


class TestRule:
    """Test cases for Rule class"""
    
    def test_rule_creation(self):
        """Test rule creation"""
        rule = Rule("test_rule", 1.0, "expected_value")
        assert rule.id == "test_rule"
        assert rule.weight == 1.0
        assert rule.expect == "expected_value"


class TestWebRubric:
    """Test cases for web Rubric class"""
    
    def test_rubric_creation(self):
        """Test rubric creation"""
        rules = [Rule("test", 1.0, "expected")]
        rubric = WebRubric("https://example.com", {"h1": "h1"}, rules, 0.8)
        assert rubric.url == "https://example.com"
        assert rubric.selectors == {"h1": "h1"}
        assert len(rubric.rules) == 1
        assert rubric.min_pass_rate == 0.8
    
    def test_evaluate_grade_a(self):
        """Test evaluation for A grade (>=90%)"""
        rules = [Rule("test1", 1.0, "expected")]
        rubric = WebRubric("https://example.com", {}, rules, 0.8)
        
        observations = {"test1": True}
        result = rubric.evaluate(observations)
        
        assert result["pass_rate"] == 1.0
        assert result["letter_grade"] == "A"
        assert result["passed"] == True
    
    def test_evaluate_grade_c(self):
        """Test evaluation for C grade (70-79%)"""
        rules = [Rule("test1", 0.7, "expected"), Rule("test2", 0.3, "expected")]
        rubric = WebRubric("https://example.com", {}, rules, 0.8)
        
        observations = {"test1": True, "test2": False}
        result = rubric.evaluate(observations)
        
        assert result["pass_rate"] == 0.7
        assert result["letter_grade"] == "C"
        assert result["passed"] == False
    
    def test_evaluate_grade_f(self):
        """Test evaluation for F grade (<60%)"""
        rules = [Rule("test1", 1.0, "expected")]
        rubric = WebRubric("https://example.com", {}, rules, 0.8)
        
        observations = {"test1": False}
        result = rubric.evaluate(observations)
        
        assert result["pass_rate"] == 0.0
        assert result["letter_grade"] == "F"
        assert result["passed"] == False
# --- SENTINEL END RUBRIC MODEL TESTS ---
