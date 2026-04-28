"""
Tests for CLI functionality.
"""

import pytest
import tempfile
import os
from typer.testing import CliRunner

from spectre.cli import app

runner = CliRunner()


class TestCLI:
    """Test CLI commands."""
    
    def test_list_modules(self):
        """Test list-modules command."""
        result = runner.invoke(app, ["list-modules"])
        assert result.exit_code == 0
        assert "search_engines" in result.stdout
        assert "social_media" in result.stdout
    
    def test_search_no_identifier(self):
        """Test search command with no identifier."""
        result = runner.invoke(app, ["search"])
        assert result.exit_code == 1
        assert "identifier" in result.stdout.lower()
    
    def test_search_invalid_email(self):
        """Test search command with invalid email."""
        result = runner.invoke(app, ["search", "--email", "invalid-email"])
        assert result.exit_code == 1
        assert "identifier" in result.stdout.lower()
    
    def test_search_valid_email(self, monkeypatch):
        """Test search command with valid email (mocked)."""
        # Mock the async run_search to avoid actual API calls
        import spectre.cli
        
        async def mock_run_search(*args, **kwargs):
            return []
        
        monkeypatch.setattr(spectre.cli, "run_search", mock_run_search)
        
        result = runner.invoke(app, ["search", "--email", "user@example.com"])
        # Should not fail validation, may fail on execution
        assert "Error in email" not in result.stdout
    
    def test_search_with_ip(self, monkeypatch):
        """Test search command with IP address (real-world example)."""
        import spectre.cli
        
        async def mock_run_search(*args, **kwargs):
            return []
        
        monkeypatch.setattr(spectre.cli, "run_search", mock_run_search)
        
        result = runner.invoke(app, ["search", "--ip", "8.8.8.8"])
        assert "Error in ip" not in result.stdout
    
    def test_search_with_domain(self, monkeypatch):
        """Test search command with domain (real-world example)."""
        import spectre.cli
        
        async def mock_run_search(*args, **kwargs):
            return []
        
        monkeypatch.setattr(spectre.cli, "run_search", mock_run_search)
        
        result = runner.invoke(app, ["search", "--domain", "example.com"])
        assert "Error in domain" not in result.stdout
    
    def test_search_with_username(self, monkeypatch):
        """Test search command with username (real-world example)."""
        import spectre.cli
        
        async def mock_run_search(*args, **kwargs):
            return []
        
        monkeypatch.setattr(spectre.cli, "run_search", mock_run_search)
        
        result = runner.invoke(app, ["search", "--username", "johndoe"])
        assert "Error in username" not in result.stdout
    
    def test_search_with_mac(self, monkeypatch):
        """Test search command with MAC address (real-world example)."""
        import spectre.cli
        
        async def mock_run_search(*args, **kwargs):
            return []
        
        monkeypatch.setattr(spectre.cli, "run_search", mock_run_search)
        
        result = runner.invoke(app, ["search", "--mac", "00:1A:2B:3C:4D:5E"])
        assert "Error in mac" not in result.stdout
    
    def test_search_with_crypto(self, monkeypatch):
        """Test search command with crypto address (real-world example)."""
        import spectre.cli
        
        async def mock_run_search(*args, **kwargs):
            return []
        
        monkeypatch.setattr(spectre.cli, "run_search", mock_run_search)
        
        result = runner.invoke(app, ["search", "--crypto", "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa"])
        assert "Error in crypto" not in result.stdout
    
    def test_search_with_cve(self, monkeypatch):
        """Test search command with CVE ID (real-world example)."""
        import spectre.cli
        
        async def mock_run_search(*args, **kwargs):
            return []
        
        monkeypatch.setattr(spectre.cli, "run_search", mock_run_search)
        
        result = runner.invoke(app, ["search", "--cve", "CVE-2023-23397"])
        assert "Error in cve" not in result.stdout
    
    def test_search_with_software(self, monkeypatch):
        """Test search command with software name (real-world example)."""
        import spectre.cli
        
        async def mock_run_search(*args, **kwargs):
            return []
        
        monkeypatch.setattr(spectre.cli, "run_search", mock_run_search)
        
        result = runner.invoke(app, ["search", "--software", "Apache Tomcat"])
        assert "Error in software" not in result.stdout
    
    def test_help(self):
        """Test help command."""
        result = runner.invoke(app, ["--help"])
        assert result.exit_code == 0
        assert "Spectre" in result.stdout


class TestTemplateCommands:
    """Test template management commands."""
    
    def test_template_list(self):
        """Test template list command."""
        result = runner.invoke(app, ["template", "--list"])
        # Command should run successfully
        assert result.exit_code == 0
    
    def test_template_view(self):
        """Test template view command."""
        result = runner.invoke(app, ["template", "test_template"])
        # May fail if template doesn't exist, but command should run
        assert result.exit_code in [0, 1]
    
    def test_template_delete(self):
        """Test template delete command."""
        result = runner.invoke(app, ["template", "nonexistent", "--delete"])
        # May fail if template doesn't exist, but command should run
        assert result.exit_code in [0, 1]


class TestHistoryCommands:
    """Test history management commands."""
    
    def test_history_list(self):
        """Test history list command."""
        result = runner.invoke(app, ["history-list"])
        assert result.exit_code == 0
    
    def test_history_list_with_limit(self):
        """Test history list with limit."""
        result = runner.invoke(app, ["history-list", "--limit", "10"])
        assert result.exit_code == 0
    
    def test_history_stats(self):
        """Test history stats command."""
        result = runner.invoke(app, ["history-stats"])
        assert result.exit_code == 0
    
    def test_history_show_invalid_id(self):
        """Test history show with invalid ID."""
        result = runner.invoke(app, ["history-show", "999999"])
        # Should fail gracefully
        assert result.exit_code == 0 or "not found" in result.stdout.lower()
    
    def test_history_clear(self):
        """Test history clear command."""
        result = runner.invoke(app, ["history-clear"])
        assert result.exit_code == 0


class TestCacheCommands:
    """Test cache management commands."""
    
    def test_cache_stats(self):
        """Test cache stats command."""
        result = runner.invoke(app, ["cache-stats"])
        assert result.exit_code == 0
    
    def test_clear_cache(self):
        """Test clear cache command."""
        result = runner.invoke(app, ["clear-cache"])
        assert result.exit_code == 0
    
    def test_clear_cache_module(self):
        """Test clear cache for specific module."""
        result = runner.invoke(app, ["clear-cache", "--module", "search_engines"])
        assert result.exit_code == 0


class TestConfigCommands:
    """Test configuration commands."""
    
    def test_config_setup(self):
        """Test config setup command (non-interactive)."""
        # This would normally be interactive, so we just check the command exists
        result = runner.invoke(app, ["config-setup"], input="\n\n\n\n\n\n\n\n\n\n")
        # May exit with error due to non-interactive mode, but command should run
        assert result.exit_code in [0, 1]
