"""
Tests for utility functions.
"""

import json

from spectre.utils.formatters import format_results_json
from spectre.utils.progress import ProgressTracker
from spectre.modules.base import ModuleResult


class TestFormatters:
    """Test output formatting functions."""
    
    def test_format_results_json(self):
        """Test JSON result formatting."""
        query = {
            "email": "user@example.com",
            "phone": None,
            "name": "John Doe",
        }
        
        results = [
            ModuleResult(
                module_name="test_module",
                success=True,
                data={"key": "value"},
                results_count=5,
                execution_time_ms=100.0,
            )
        ]
        
        output = format_results_json(query, results, 1.5)
        
        # Parse JSON to verify structure
        parsed = json.loads(output)
        
        assert parsed["query"] == query
        assert "timestamp" in parsed
        assert "results" in parsed
        assert "summary" in parsed
        assert parsed["summary"]["total_modules_run"] == 1
        assert parsed["summary"]["modules_with_results"] == 1
        assert parsed["summary"]["execution_time_seconds"] == 1.5
    
    def test_format_results_json_with_error(self):
        """Test JSON formatting with error result."""
        query = {"email": "user@example.com", "phone": None, "name": None}
        
        results = [
            ModuleResult(
                module_name="error_module",
                success=False,
                error="Test error",
            )
        ]
        
        output = format_results_json(query, results, 0.5)
        parsed = json.loads(output)
        
        assert parsed["results"]["error_module"]["success"] is False
        assert parsed["results"]["error_module"]["error"] == "Test error"


class TestProgressTracker:
    """Test progress tracking."""
    
    def test_initialization(self):
        """Test ProgressTracker initialization."""
        tracker = ProgressTracker(total_modules=5)
        assert tracker.total_modules == 5
        assert tracker.completed_modules == 0
        assert len(tracker.results) == 0
    
    def test_add_result(self):
        """Test adding a result."""
        tracker = ProgressTracker(total_modules=5)
        
        result = ModuleResult(
            module_name="test",
            success=True,
            results_count=3,
            execution_time_ms=100.0,
        )
        
        tracker.add_result(result)
        
        assert tracker.completed_modules == 1
        assert len(tracker.results) == 1
        assert tracker.results[0] == result
    
    def test_get_progress(self):
        """Test progress calculation."""
        tracker = ProgressTracker(total_modules=4)
        assert tracker.get_progress() == 0.0
        
        tracker.add_result(ModuleResult(
            module_name="test",
            success=True,
            results_count=1,
            execution_time_ms=100.0,
        ))
        
        assert tracker.get_progress() == 25.0
    
    def test_is_complete(self):
        """Test completion check."""
        tracker = ProgressTracker(total_modules=2)
        assert tracker.is_complete() is False
        
        tracker.add_result(ModuleResult(
            module_name="test1",
            success=True,
            results_count=1,
            execution_time_ms=100.0,
        ))
        assert tracker.is_complete() is False
        
        tracker.add_result(ModuleResult(
            module_name="test2",
            success=True,
            results_count=1,
            execution_time_ms=100.0,
        ))
        assert tracker.is_complete() is True
    
    def test_get_summary(self):
        """Test summary generation."""
        tracker = ProgressTracker(total_modules=3)
        
        tracker.add_result(ModuleResult(
            module_name="test1",
            success=True,
            results_count=5,
            execution_time_ms=100.0,
        ))
        
        tracker.add_result(ModuleResult(
            module_name="test2",
            success=True,
            results_count=0,
            execution_time_ms=100.0,
        ))
        
        summary = tracker.get_summary()
        
        assert summary["total_modules"] == 3
        assert summary["completed_modules"] == 2
        assert summary["modules_with_results"] == 1
        assert summary["total_results"] == 5
