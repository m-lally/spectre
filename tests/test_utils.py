"""
Tests for utility functions.
"""

import json

from spectre.utils.formatters import format_results_json
from spectre.utils.progress import ProgressTracker
from spectre.utils.filtering import (
    filter_results,
    sort_results,
    limit_results,
    apply_filters_and_sorting,
)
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


class TestFiltering:
    """Test result filtering and sorting functions."""
    
    def test_filter_results_by_module(self):
        """Test filtering results by module name."""
        results = [
            ModuleResult(module_name="module1", success=True, data={}, results_count=1, execution_time_ms=100.0),
            ModuleResult(module_name="module2", success=True, data={}, results_count=2, execution_time_ms=200.0),
            ModuleResult(module_name="module1", success=False, error="error", results_count=0, execution_time_ms=0.0),
        ]
        
        filtered = filter_results(results, filter_module="module1")
        
        assert len(filtered) == 2
        assert all(r.module_name == "module1" for r in filtered)
    
    def test_filter_results_by_success(self):
        """Test filtering results by success status."""
        results = [
            ModuleResult(module_name="module1", success=True, data={}, results_count=1, execution_time_ms=100.0),
            ModuleResult(module_name="module2", success=False, error="error", results_count=0, execution_time_ms=0.0),
            ModuleResult(module_name="module3", success=True, data={}, results_count=3, execution_time_ms=300.0),
        ]
        
        filtered = filter_results(results, filter_success=True)
        
        assert len(filtered) == 2
        assert all(r.success for r in filtered)
    
    def test_filter_results_combined(self):
        """Test filtering by both module and success."""
        results = [
            ModuleResult(module_name="module1", success=True, data={}, results_count=1, execution_time_ms=100.0),
            ModuleResult(module_name="module1", success=False, error="error", results_count=0, execution_time_ms=0.0),
            ModuleResult(module_name="module2", success=True, data={}, results_count=2, execution_time_ms=200.0),
        ]
        
        filtered = filter_results(results, filter_module="module1", filter_success=True)
        
        assert len(filtered) == 1
        assert filtered[0].module_name == "module1"
        assert filtered[0].success is True
    
    def test_filter_results_no_filter(self):
        """Test filtering with no filters applied."""
        results = [
            ModuleResult(module_name="module1", success=True, data={}, results_count=1, execution_time_ms=100.0),
            ModuleResult(module_name="module2", success=False, error="error", results_count=0, execution_time_ms=0.0),
        ]
        
        filtered = filter_results(results)
        
        assert len(filtered) == 2
    
    def test_sort_results_by_time(self):
        """Test sorting results by execution time."""
        results = [
            ModuleResult(module_name="module1", success=True, data={}, results_count=1, execution_time_ms=300.0),
            ModuleResult(module_name="module2", success=True, data={}, results_count=2, execution_time_ms=100.0),
            ModuleResult(module_name="module3", success=True, data={}, results_count=3, execution_time_ms=200.0),
        ]
        
        sorted_results = sort_results(results, sort_by="time")
        
        assert sorted_results[0].execution_time_ms == 100.0
        assert sorted_results[1].execution_time_ms == 200.0
        assert sorted_results[2].execution_time_ms == 300.0
    
    def test_sort_results_by_time_desc(self):
        """Test sorting results by execution time descending."""
        results = [
            ModuleResult(module_name="module1", success=True, data={}, results_count=1, execution_time_ms=100.0),
            ModuleResult(module_name="module2", success=True, data={}, results_count=2, execution_time_ms=300.0),
        ]
        
        sorted_results = sort_results(results, sort_by="time", sort_desc=True)
        
        assert sorted_results[0].execution_time_ms == 300.0
        assert sorted_results[1].execution_time_ms == 100.0
    
    def test_sort_results_by_count(self):
        """Test sorting results by results count."""
        results = [
            ModuleResult(module_name="module1", success=True, data={}, results_count=5, execution_time_ms=100.0),
            ModuleResult(module_name="module2", success=True, data={}, results_count=1, execution_time_ms=200.0),
            ModuleResult(module_name="module3", success=True, data={}, results_count=10, execution_time_ms=300.0),
        ]
        
        sorted_results = sort_results(results, sort_by="count")
        
        assert sorted_results[0].results_count == 1
        assert sorted_results[1].results_count == 5
        assert sorted_results[2].results_count == 10
    
    def test_sort_results_default(self):
        """Test default sorting (no change)."""
        results = [
            ModuleResult(module_name="module1", success=True, data={}, results_count=1, execution_time_ms=100.0),
            ModuleResult(module_name="module2", success=True, data={}, results_count=2, execution_time_ms=200.0),
        ]
        
        sorted_results = sort_results(results, sort_by="default")
        
        assert sorted_results == results
    
    def test_sort_results_unknown_criteria(self):
        """Test sorting with unknown criteria (no change)."""
        results = [
            ModuleResult(module_name="module1", success=True, data={}, results_count=1, execution_time_ms=100.0),
        ]
        
        sorted_results = sort_results(results, sort_by="unknown")
        
        assert sorted_results == results
    
    def test_limit_results(self):
        """Test limiting results."""
        results = [
            ModuleResult(module_name="module1", success=True, data={}, results_count=1, execution_time_ms=100.0),
            ModuleResult(module_name="module2", success=True, data={}, results_count=2, execution_time_ms=200.0),
            ModuleResult(module_name="module3", success=True, data={}, results_count=3, execution_time_ms=300.0),
        ]
        
        limited = limit_results(results, limit=2)
        
        assert len(limited) == 2
        assert limited[0].module_name == "module1"
        assert limited[1].module_name == "module2"
    
    def test_limit_results_none(self):
        """Test limiting with None (no limit)."""
        results = [
            ModuleResult(module_name="module1", success=True, data={}, results_count=1, execution_time_ms=100.0),
            ModuleResult(module_name="module2", success=True, data={}, results_count=2, execution_time_ms=200.0),
        ]
        
        limited = limit_results(results, limit=None)
        
        assert len(limited) == 2
    
    def test_limit_results_zero(self):
        """Test limiting with 0 (no limit)."""
        results = [
            ModuleResult(module_name="module1", success=True, data={}, results_count=1, execution_time_ms=100.0),
        ]
        
        limited = limit_results(results, limit=0)
        
        assert len(limited) == 1
    
    def test_limit_results_negative(self):
        """Test limiting with negative value (no limit)."""
        results = [
            ModuleResult(module_name="module1", success=True, data={}, results_count=1, execution_time_ms=100.0),
        ]
        
        limited = limit_results(results, limit=-1)
        
        assert len(limited) == 1
    
    def test_apply_filters_and_sorting(self):
        """Test applying all operations in sequence."""
        results = [
            ModuleResult(module_name="module1", success=True, data={}, results_count=5, execution_time_ms=300.0),
            ModuleResult(module_name="module2", success=False, error="error", results_count=0, execution_time_ms=0.0),
            ModuleResult(module_name="module1", success=True, data={}, results_count=1, execution_time_ms=100.0),
            ModuleResult(module_name="module3", success=True, data={}, results_count=10, execution_time_ms=200.0),
        ]
        
        processed = apply_filters_and_sorting(
            results,
            filter_module="module1",
            filter_success=True,
            sort_by="time",
            limit=1
        )
        
        assert len(processed) == 1
        assert processed[0].module_name == "module1"
        assert processed[0].execution_time_ms == 100.0
