"""
Unit tests for the Dark Web Intelligence module.

Tests coverage for:
- Module initialization and properties
- Intelligence X dark web search API
- HaveIBeenPwned credential leak checking
- Paste site monitoring (Pastebin, etc.)
- ThreatCrowd threat intelligence feeds
- Error handling for API failures
- Results structure validation

Note: All external API calls are mocked to ensure fast, reliable tests.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from spectre.modules.dark_web import DarkWebModule


class TestDarkWebModule:
    """Test dark web module."""
    
    def test_module_properties(self):
        """Test module name and description."""
        module = DarkWebModule(api_keys={})
        
        assert module.name == "dark_web"
        assert "dark web" in module.description.lower()
    
    @pytest.mark.asyncio
    async def test_dark_web_no_email(self):
        """Test dark web search without email."""
        module = DarkWebModule(api_keys={})
        
        result = await module.search()
        
        assert result.success is True
        assert result.module_name == "dark_web"
        # Without email, no dark web sources are queried
        assert result.data == {}
        assert result.results_count == 0
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_dark_web_with_email(self):
        """Test dark web search with email."""
        module = DarkWebModule(api_keys={})
        
        result = await module.search(email="test@example.com")
        
        assert result.success is True
        assert result.module_name == "dark_web"
        assert isinstance(result.data, dict)
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_intelx_darkweb_search(self):
        """Test Intelligence X dark web search."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "records": [
                {"type": "leak", "source": "test", "data": "test@example.com"},
                {"type": "darknet", "source": "market", "data": "test data"}
            ]
        }
        
        module = DarkWebModule(api_keys={"intelx": "test_key"})
        module.client.get = AsyncMock(return_value=mock_response)
        
        result = await module.search(email="test@example.com")
        
        assert result.success is True
        assert "intelx_darkweb" in result.data
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_credential_leaks_check(self):
        """Test credential leaks check."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"Name": "TestBreach", "Title": "Test", "Domain": "test.com"}
        ]
        
        module = DarkWebModule(api_keys={})
        module.client.get = AsyncMock(return_value=mock_response)
        
        result = await module._check_credential_leaks("test@example.com")
        
        assert isinstance(result, dict)
        assert "sources" in result
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_paste_sites_check(self):
        """Test paste sites monitoring check."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        
        module = DarkWebModule(api_keys={})
        module.client.get = AsyncMock(return_value=mock_response)
        
        result = await module._check_paste_sites("test@example.com")
        
        assert isinstance(result, dict)
        assert "pastes" in result
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_threat_intel_check(self):
        """Test threat intelligence check."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "response_code": "1",
            "domains": ["test.com", "example.com"]
        }
        
        module = DarkWebModule(api_keys={"threatcrowd": "test_key"})
        module.client.get = AsyncMock(return_value=mock_response)
        
        result = await module._check_threat_intel(email="test@example.com", name="testuser")
        
        assert isinstance(result, dict)
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_dark_web_returns_results_structure(self):
        """Test that dark web module returns proper result structure."""
        module = DarkWebModule(api_keys={})
        
        result = await module.search(email="test@example.com")
        
        assert hasattr(result, "module_name")
        assert hasattr(result, "success")
        assert hasattr(result, "data")
        assert hasattr(result, "results_count")
        assert hasattr(result, "execution_time_ms")
        
        assert result.module_name == "dark_web"
        assert isinstance(result.success, bool)
        
        await module.close()
