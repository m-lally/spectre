"""
Integration tests for SocialMediaModule.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock

from spectre.modules.social_media import SocialMediaModule
from spectre.modules.base import ModuleResult


@pytest.mark.asyncio
async def test_social_media_with_name():
    """Test social media module with name search."""
    module = SocialMediaModule(api_keys={})
    
    result = await module.search(name="johndoe")
    
    assert result.success is True
    assert result.module_name == "social_media"
    assert isinstance(result.data, dict)
    
    await module.close()


@pytest.mark.asyncio
async def test_social_media_with_email():
    """Test social media module with email."""
    module = SocialMediaModule(api_keys={})
    
    result = await module.search(email="test@example.com")
    
    assert result.success is True
    assert result.module_name == "social_media"
    assert isinstance(result.data, dict)
    
    await module.close()


@pytest.mark.asyncio
async def test_social_media_generic_search():
    """Test generic social media search."""
    module = SocialMediaModule(api_keys={})
    
    result = await module.search(name="testuser")
    
    # Generic search should return results
    assert result.success is True
    if "generic" in result.data:
        generic_results = result.data["generic"]
        assert isinstance(generic_results, list)
    
    await module.close()


@pytest.mark.asyncio
async def test_social_media_reddit_search():
    """Test Reddit search with mock."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "data": {
            "name": "testuser",
            "karma": 100
        }
    }
    
    module = SocialMediaModule(api_keys={"reddit": "test_key"})
    module.client.get = AsyncMock(return_value=mock_response)
    
    result = await module.search(name="testuser")
    
    assert result.success is True
    assert "reddit" in result.data
    
    await module.close()


@pytest.mark.asyncio
async def test_social_media_returns_results_structure():
    """Test that social media module returns proper result structure."""
    module = SocialMediaModule(api_keys={})
    
    result = await module.search(name="testuser")
    
    # Verify result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    assert hasattr(result, "data")
    assert hasattr(result, "results_count")
    assert hasattr(result, "execution_time_ms")
    
    assert result.module_name == "social_media"
    assert isinstance(result.success, bool)
    assert isinstance(result.results_count, int)
    
    await module.close()
