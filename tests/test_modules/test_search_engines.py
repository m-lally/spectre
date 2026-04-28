"""
Integration tests for SearchEnginesModule.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock

from spectre.modules.search_engines import SearchEnginesModule
from spectre.modules.base import ModuleResult


@pytest.mark.asyncio
async def test_search_engines_with_no_api_keys():
    """Test search engines module with no API keys (should use DuckDuckGo)."""
    module = SearchEnginesModule(api_keys={})
    
    result = await module.search(email="test@example.com")
    
    assert result.success is True
    assert result.module_name == "search_engines"
    assert isinstance(result.data, dict)
    assert "duckduckgo" in result.data or len(result.data) == 0
    
    await module.close()


@pytest.mark.asyncio
async def test_search_engines_with_google_api():
    """Test search engines module with Google API key."""
    # Mock the HTTP client
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "items": [
            {"title": "Test Result", "link": "https://example.com"}
        ]
    }
    
    module = SearchEnginesModule(api_keys={"google_search": "test_key", "google_cx": "test_cx"})
    module.client.get = AsyncMock(return_value=mock_response)
    
    result = await module.search(email="test@example.com")
    
    assert result.success is True
    assert result.module_name == "search_engines"
    assert "google" in result.data
    
    await module.close()


@pytest.mark.asyncio
async def test_search_engines_builds_queries():
    """Test that search engines builds correct queries."""
    module = SearchEnginesModule(api_keys={})
    
    # Test email queries
    email_queries = module._build_queries(email="test@example.com")
    assert '"test@example.com"' in email_queries
    assert "filetype:txt" in " ".join(email_queries)
    
    # Test phone queries
    phone_queries = module._build_queries(phone="+1234567890")
    assert '"+1234567890"' in phone_queries
    
    # Test name queries
    name_queries = module._build_queries(name="John Doe")
    assert '"John Doe"' in name_queries
    
    # Test combined queries
    combined_queries = module._build_queries(
        email="test@example.com",
        phone="+1234567890",
        name="John Doe"
    )
    assert len(combined_queries) > 0
    
    await module.close()


@pytest.mark.asyncio
async def test_search_engines_returns_results():
    """Test that search engines module returns results structure."""
    module = SearchEnginesModule(api_keys={})
    
    result = await module.search(email="test@example.com")
    
    # Verify result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    assert hasattr(result, "data")
    assert hasattr(result, "results_count")
    assert hasattr(result, "execution_time_ms")
    
    # Verify types
    assert isinstance(result.module_name, str)
    assert isinstance(result.success, bool)
    assert isinstance(result.data, dict) or result.data is None
    assert isinstance(result.results_count, int)
    assert isinstance(result.execution_time_ms, float)
    
    await module.close()
