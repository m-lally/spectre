"""
Unit tests for output formatters.
"""

import pytest

from spectre.config import ScoringConfig
from spectre.modules.base import ModuleResult
from spectre.utils.formatters import (
    format_results_csv,
    format_results_html,
    format_results_json,
    format_results_pretty,
)


class TestFormatters:
    """Test output formatter functions."""
    
    def test_format_results_json(self):
        """Test JSON formatter."""
        query = {"email": "test@example.com", "phone": None, "name": None}
        results = [
            ModuleResult(
                module_name="test_module",
                success=True,
                data={"result": "test_data"},
                results_count=1,
                execution_time_ms=100.0,
            )
        ]
        
        output = format_results_json(query, results, 0.1)
        
        assert "query" in output
        assert "test@example.com" in output
        assert "results" in output
        assert "summary" in output
    
    def test_format_results_pretty(self):
        """Test pretty formatter (should be same as JSON)."""
        query = {"email": "test@example.com", "phone": None, "name": None}
        results = [
            ModuleResult(
                module_name="test_module",
                success=True,
                data={"result": "test_data"},
                results_count=1,
                execution_time_ms=100.0,
            )
        ]
        
        output = format_results_pretty(query, results, 0.1)
        
        assert "query" in output
        assert "test@example.com" in output
    
    def test_format_results_html(self):
        """Test HTML formatter."""
        query = {"email": "test@example.com", "phone": None, "name": None}
        results = [
            ModuleResult(
                module_name="test_module",
                success=True,
                data={"result": "test_data"},
                results_count=1,
                execution_time_ms=100.0,
            )
        ]
        
        output = format_results_html(query, results, 0.1)
        
        assert "<!DOCTYPE html>" in output
        assert "<html" in output
        assert "Spectre OSINT Report" in output
        assert "test@example.com" in output
        assert "test_module" in output
    
    def test_format_results_csv(self):
        """Test CSV formatter."""
        query = {"email": "test@example.com", "phone": None, "name": None}
        results = [
            ModuleResult(
                module_name="test_module",
                success=True,
                data={"result": "test_data"},
                results_count=1,
                execution_time_ms=100.0,
            )
        ]
        
        output = format_results_csv(query, results, 0.1)
        
        assert "Type,Module,Field,Value" in output
        assert "Query" in output
        assert "test@example.com" in output
        assert "test_module" in output
    
    def test_format_results_html_with_scoring(self):
        """Test HTML formatter with scoring enabled."""
        query = {"email": "test@example.com", "phone": None, "name": None}
        results = [
            ModuleResult(
                module_name="test_module",
                success=True,
                data={"email": "test@example.com"},
                results_count=1,
                execution_time_ms=100.0,
            )
        ]
        
        scoring_config = ScoringConfig(enabled=True, enable_deduplication=True)
        output = format_results_html(query, results, 0.1, scoring_config)
        
        assert "<!DOCTYPE html>" in output
        assert "Scored Results" in output or "test_module" in output
    
    def test_format_results_csv_with_scoring(self):
        """Test CSV formatter with scoring enabled."""
        query = {"email": "test@example.com", "phone": None, "name": None}
        results = [
            ModuleResult(
                module_name="test_module",
                success=True,
                data={"email": "test@example.com"},
                results_count=1,
                execution_time_ms=100.0,
            )
        ]
        
        scoring_config = ScoringConfig(enabled=True, enable_deduplication=True)
        output = format_results_csv(query, results, 0.1, scoring_config)
        
        assert "Type,Module,Field,Value" in output
        assert "test_module" in output
    
    def test_format_results_json_with_error(self):
        """Test JSON formatter with failed module."""
        query = {"email": "test@example.com", "phone": None, "name": None}
        results = [
            ModuleResult(
                module_name="test_module",
                success=False,
                error="API error",
                results_count=0,
                execution_time_ms=0.0,
            )
        ]
        
        output = format_results_json(query, results, 0.0)
        
        assert "error" in output
        assert "API error" in output
    
    def test_format_results_html_with_error(self):
        """Test HTML formatter with failed module."""
        query = {"email": "test@example.com", "phone": None, "name": None}
        results = [
            ModuleResult(
                module_name="test_module",
                success=False,
                error="API error",
                results_count=0,
                execution_time_ms=0.0,
            )
        ]
        
        output = format_results_html(query, results, 0.0)
        
        assert "<!DOCTYPE html>" in output
        assert "test_module" in output
        assert "Error" in output
    
    def test_format_results_csv_with_error(self):
        """Test CSV formatter with failed module."""
        query = {"email": "test@example.com", "phone": None, "name": None}
        results = [
            ModuleResult(
                module_name="test_module",
                success=False,
                error="API error",
                results_count=0,
                execution_time_ms=0.0,
            )
        ]
        
        output = format_results_csv(query, results, 0.0)
        
        assert "Type,Module,Field,Value" in output
        assert "Error" in output
        assert "API error" in output
    
    def test_format_results_empty(self):
        """Test formatters with empty results."""
        query = {"email": "test@example.com", "phone": None, "name": None}
        results = []
        
        json_output = format_results_json(query, results, 0.0)
        html_output = format_results_html(query, results, 0.0)
        csv_output = format_results_csv(query, results, 0.0)
        
        assert "query" in json_output
        assert "<!DOCTYPE html>" in html_output
        assert "Type,Module,Field,Value" in csv_output

    def test_format_results_json_with_scoring(self):
        """Test JSON formatter with scoring enabled."""
        query = {"email": "test@example.com"}
        results = [
            ModuleResult(
                module_name="test_module",
                success=True,
                data={"email": "test@example.com"},
                results_count=1,
                execution_time_ms=100.0,
            )
        ]
        
        scoring_config = ScoringConfig(enabled=True, enable_deduplication=True)
        output = format_results_json(query, results, 0.1, scoring_config)
        
        assert "query" in output
        assert "test@example.com" in output

    def test_format_results_json_multiple_modules(self):
        """Test JSON formatter with multiple modules."""
        query = {"email": "test@example.com"}
        results = [
            ModuleResult(
                module_name="module1",
                success=True,
                data={"result": "data1"},
                results_count=1,
                execution_time_ms=100.0,
            ),
            ModuleResult(
                module_name="module2",
                success=True,
                data={"result": "data2"},
                results_count=2,
                execution_time_ms=200.0,
            )
        ]
        
        output = format_results_json(query, results, 0.3)
        
        assert "module1" in output
        assert "module2" in output
        assert "total_modules_run" in output

    def test_format_results_pretty_with_error(self):
        """Test pretty formatter with error."""
        query = {"email": "test@example.com"}
        results = [
            ModuleResult(
                module_name="test_module",
                success=False,
                error="API error",
                results_count=0,
                execution_time_ms=0.0,
            )
        ]
        
        output = format_results_pretty(query, results, 0.0)
        
        assert "error" in output or "API error" in output

    def test_format_results_html_multiple_results(self):
        """Test HTML formatter with multiple results."""
        query = {"email": "test@example.com"}
        results = [
            ModuleResult(
                module_name="module1",
                success=True,
                data={"result": "data1"},
                results_count=1,
                execution_time_ms=100.0,
            ),
            ModuleResult(
                module_name="module2",
                success=True,
                data={"result": "data2"},
                results_count=1,
                execution_time_ms=100.0,
            )
        ]
        
        output = format_results_html(query, results, 0.2)
        
        assert "module1" in output
        assert "module2" in output

    def test_format_results_csv_multiple_results(self):
        """Test CSV formatter with multiple results."""
        query = {"email": "test@example.com"}
        results = [
            ModuleResult(
                module_name="module1",
                success=True,
                data={"result": "data1"},
                results_count=1,
                execution_time_ms=100.0,
            ),
            ModuleResult(
                module_name="module2",
                success=True,
                data={"result": "data2"},
                results_count=1,
                execution_time_ms=100.0,
            )
        ]
        
        output = format_results_csv(query, results, 0.2)
        
        assert "module1" in output
        assert "module2" in output

    def test_format_results_json_with_list_data(self):
        """Test JSON formatter with nested list data in dict."""
        query = {"email": "test@example.com"}
        results = [
            ModuleResult(
                module_name="test_module",
                success=True,
                data={"items": ["item1", "item2", "item3"]},
                results_count=3,
                execution_time_ms=100.0,
            )
        ]
        
        output = format_results_json(query, results, 0.1)
        
        assert "query" in output
        assert "test@example.com" in output

    def test_format_results_csv_with_list_data(self):
        """Test CSV formatter with nested list data in dict."""
        query = {"email": "test@example.com"}
        results = [
            ModuleResult(
                module_name="test_module",
                success=True,
                data={"items": ["item1", "item2"]},
                results_count=2,
                execution_time_ms=100.0,
            )
        ]
        
        output = format_results_csv(query, results, 0.1)
        
        assert "items" in output

    def test_format_results_json_summary_fields(self):
        """Test JSON formatter summary fields."""
        query = {"email": "test@example.com"}
        results = [
            ModuleResult(
                module_name="test_module",
                success=True,
                data={"result": "data"},
                results_count=5,
                execution_time_ms=100.0,
            )
        ]
        
        output = format_results_json(query, results, 2.5)
        
        assert "total_modules_run" in output
        assert "modules_with_results" in output
        assert "execution_time_seconds" in output

    def test_format_results_csv_summary_fields(self):
        """Test CSV formatter summary fields."""
        query = {"email": "test@example.com"}
        results = [
            ModuleResult(
                module_name="test_module",
                success=True,
                data={"result": "data"},
                results_count=5,
                execution_time_ms=100.0,
            )
        ]
        
        output = format_results_csv(query, results, 2.5)
        
        assert "Execution Time" in output
        assert "Modules Run" in output
        assert "Total Results" in output
        assert "2.50s" in output

    def test_format_results_json_timestamp(self):
        """Test JSON formatter includes timestamp."""
        query = {"email": "test@example.com"}
        results = [
            ModuleResult(
                module_name="test_module",
                success=True,
                data={"result": "data"},
                results_count=1,
                execution_time_ms=100.0,
            )
        ]
        
        output = format_results_json(query, results, 0.1)
        
        assert "timestamp" in output

    def test_format_results_json_module_execution_time(self):
        """Test JSON formatter includes module execution time."""
        query = {"email": "test@example.com"}
        results = [
            ModuleResult(
                module_name="test_module",
                success=True,
                data={"result": "data"},
                results_count=1,
                execution_time_ms=150.5,
            )
        ]
        
        output = format_results_json(query, results, 0.1)
        
        assert "execution_time_ms" in output

    def test_format_results_csv_module_details(self):
        """Test CSV formatter includes module details."""
        query = {"email": "test@example.com"}
        results = [
            ModuleResult(
                module_name="test_module",
                success=True,
                data={"result": "data"},
                results_count=5,
                execution_time_ms=250.75,
            )
        ]
        
        output = format_results_csv(query, results, 0.3)
        
        assert "Status" in output
        assert "Results Count" in output
        assert "Execution Time (ms)" in output
        assert "250.75" in output
