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
