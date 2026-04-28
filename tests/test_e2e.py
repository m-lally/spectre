"""
End-to-end tests for Spectre CLI.
"""

import pytest
import json
from typer.testing import CliRunner

from spectre.cli import app

runner = CliRunner()


@pytest.mark.e2e
def test_e2e_search_with_valid_email():
    """End-to-end test: Search with valid email."""
    # Mock the async run_search to avoid actual API calls
    import spectre.cli
    from spectre.modules.base import ModuleResult
    
    async def mock_run_search(query, config, progress_logger, cache_config=None, parallel=True):
        return [
            ModuleResult(
                module_name="search_engines",
                success=True,
                data={"test": "data"},
                results_count=5,
                execution_time_ms=100.0,
            ),
            ModuleResult(
                module_name="social_media",
                success=True,
                data={"platforms": ["twitter", "linkedin"]},
                results_count=2,
                execution_time_ms=150.0,
            ),
        ]
    
    # Monkey patch the run_search function
    original_run_search = spectre.cli.run_search
    spectre.cli.run_search = mock_run_search
    
    try:
        result = runner.invoke(app, ["search", "--email", "test@example.com"])
        
        # Should succeed
        assert result.exit_code == 0
        
        # Should contain output
        assert len(result.stdout) > 0
        assert "test@example.com" in result.stdout or "email" in result.stdout.lower()
    finally:
        # Restore original function
        spectre.cli.run_search = original_run_search


@pytest.mark.e2e
def test_e2e_search_with_phone():
    """End-to-end test: Search with phone number."""
    import spectre.cli
    from spectre.modules.base import ModuleResult
    
    async def mock_run_search(query, config, progress_logger, cache_config=None, parallel=True):
        return [
            ModuleResult(
                module_name="phone_lookup",
                success=True,
                data={"valid": True, "country": "US"},
                results_count=1,
                execution_time_ms=50.0,
            ),
        ]
    
    original_run_search = spectre.cli.run_search
    spectre.cli.run_search = mock_run_search
    
    try:
        result = runner.invoke(app, ["search", "--phone", "+14155552671"])
        
        assert result.exit_code == 0
        assert len(result.stdout) > 0
    finally:
        spectre.cli.run_search = original_run_search


@pytest.mark.e2e
def test_e2e_search_with_name():
    """End-to-end test: Search with name."""
    import spectre.cli
    from spectre.modules.base import ModuleResult
    
    async def mock_run_search(query, config, progress_logger, cache_config=None, parallel=True):
        return [
            ModuleResult(
                module_name="social_media",
                success=True,
                data={"profiles": ["twitter", "linkedin"]},
                results_count=2,
                execution_time_ms=200.0,
            ),
        ]
    
    original_run_search = spectre.cli.run_search
    spectre.cli.run_search = mock_run_search
    
    try:
        result = runner.invoke(app, ["search", "--name", "John Doe"])
        
        assert result.exit_code == 0
        assert len(result.stdout) > 0
    finally:
        spectre.cli.run_search = original_run_search


@pytest.mark.e2e
def test_e2e_search_with_multiple_identifiers():
    """End-to-end test: Search with multiple identifiers."""
    import spectre.cli
    from spectre.modules.base import ModuleResult
    
    async def mock_run_search(query, config, progress_logger, cache_config=None, parallel=True):
        return [
            ModuleResult(
                module_name="search_engines",
                success=True,
                data={"results": ["result1", "result2"]},
                results_count=2,
                execution_time_ms=100.0,
            ),
            ModuleResult(
                module_name="data_breaches",
                success=True,
                data={"breaches": []},
                results_count=0,
                execution_time_ms=50.0,
            ),
        ]
    
    original_run_search = spectre.cli.run_search
    spectre.cli.run_search = mock_run_search
    
    try:
        result = runner.invoke(app, [
            "search",
            "--email", "test@example.com",
            "--phone", "+14155552671",
            "--name", "John Doe"
        ])
        
        assert result.exit_code == 0
        assert len(result.stdout) > 0
    finally:
        spectre.cli.run_search = original_run_search


@pytest.mark.e2e
def test_e2e_search_with_output_file():
    """End-to-end test: Search with output file."""
    import tempfile
    import os
    
    import spectre.cli
    from spectre.modules.base import ModuleResult
    
    async def mock_run_search(query, config, progress_logger, cache_config=None, parallel=True):
        return [
            ModuleResult(
                module_name="search_engines",
                success=True,
                data={"test": "data"},
                results_count=1,
                execution_time_ms=100.0,
            ),
        ]
    
    original_run_search = spectre.cli.run_search
    spectre.cli.run_search = mock_run_search
    
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_file = f.name
        
        try:
            result = runner.invoke(app, [
                "search",
                "--email", "test@example.com",
                "--output", temp_file
            ])
            
            assert result.exit_code == 0
            assert temp_file in result.stdout
            
            # Verify file was created and contains valid JSON
            assert os.path.exists(temp_file)
            with open(temp_file, 'r') as f:
                file_content = f.read()
                output_data = json.loads(file_content)
                assert "query" in output_data
                assert "results" in output_data
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    finally:
        spectre.cli.run_search = original_run_search


@pytest.mark.e2e
def test_e2e_search_with_errors():
    """End-to-end test: Search with module errors."""
    import spectre.cli
    from spectre.modules.base import ModuleResult
    
    async def mock_run_search(query, config, progress_logger, cache_config=None, parallel=True):
        return [
            ModuleResult(
                module_name="search_engines",
                success=False,
                error="API rate limit exceeded",
            ),
            ModuleResult(
                module_name="social_media",
                success=True,
                data={"profiles": []},
                results_count=0,
                execution_time_ms=50.0,
            ),
        ]
    
    original_run_search = spectre.cli.run_search
    spectre.cli.run_search = mock_run_search
    
    try:
        result = runner.invoke(app, ["search", "--email", "test@example.com"])
        
        # Should still succeed even with errors
        assert result.exit_code == 0
        assert len(result.stdout) > 0
    finally:
        spectre.cli.run_search = original_run_search
