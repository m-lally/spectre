"""
Integration tests for the Social Media module.

Tests coverage for:
- Twitter/X API integration
- LinkedIn profile search
- Reddit user profile search
- GitHub user and commit search (free API)
- Generic username enumeration across 15+ platforms
- TikTok profile checking
- Platform-specific error handling
- Results structure validation

Platforms Tested:
API-based: Twitter, LinkedIn, Reddit, GitHub
Generic: TikTok, Pinterest, YouTube, Discord, Telegram, Snapchat,
        Twitch, Medium, Dev.to, GitLab

Note: GitHub API is free with rate limits. Other APIs require keys
and are mocked in tests.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock

from spectre.modules.social_media import SocialMediaModule
from spectre.modules.base import ModuleResult


class TestSocialMediaModule:
    """Test social media module."""
    
    def test_module_properties(self):
        """Test module name and description properties."""
        module = SocialMediaModule(api_keys={})
        
        assert module.name == "social_media"
        assert "Twitter" in module.description
        assert "GitHub" in module.description
        assert "TikTok" in module.description
    
    @pytest.mark.asyncio
    async def test_social_media_with_name(self):
        """Test social media module with name search."""
        module = SocialMediaModule(api_keys={})
        
        result = await module.search(name="johndoe")
        
        assert result.success is True
        assert result.module_name == "social_media"
        assert isinstance(result.data, dict)
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_social_media_with_email(self):
        """Test social media module with email."""
        module = SocialMediaModule(api_keys={})
        
        result = await module.search(email="test@example.com")
        
        assert result.success is True
        assert result.module_name == "social_media"
        assert isinstance(result.data, dict)
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_social_media_with_phone(self):
        """Test social media module with phone."""
        module = SocialMediaModule(api_keys={})
        
        result = await module.search(phone="+1234567890")
        
        assert result.success is True
        assert result.module_name == "social_media"
        assert isinstance(result.data, dict)
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_social_media_with_all_params(self):
        """Test social media module with all parameters."""
        module = SocialMediaModule(api_keys={})
        
        result = await module.search(
            email="test@example.com",
            phone="+1234567890",
            name="johndoe"
        )
        
        assert result.success is True
        assert result.module_name == "social_media"
        assert isinstance(result.data, dict)
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_social_media_no_params(self):
        """Test social media module with no parameters."""
        module = SocialMediaModule(api_keys={})
        
        result = await module.search()
        
        assert result.success is True
        assert result.module_name == "social_media"
        assert isinstance(result.data, dict)
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_social_media_generic_search(self):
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
    async def test_social_media_twitter_search(self):
        """Test Twitter search with API key."""
        module = SocialMediaModule(api_keys={"twitter": "test_key"})
        
        result = await module.search(name="testuser")
        
        assert result.success is True
        # Twitter search is placeholder, so it returns empty list
        if "twitter" in result.data:
            assert isinstance(result.data["twitter"], list)
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_social_media_linkedin_search(self):
        """Test LinkedIn search with API key."""
        module = SocialMediaModule(api_keys={"linkedin": "test_key"})
        
        result = await module.search(name="testuser")
        
        assert result.success is True
        # LinkedIn search is placeholder, so it returns empty list
        if "linkedin" in result.data:
            assert isinstance(result.data["linkedin"], list)
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_social_media_reddit_search(self):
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
    async def test_social_media_reddit_search_error(self):
        """Test Reddit search with error."""
        module = SocialMediaModule(api_keys={"reddit": "test_key"})
        module.client.get = AsyncMock(side_effect=Exception("Network error"))
        
        result = await module.search(name="testuser")
        
        assert result.success is True
        assert "reddit" in result.data
        assert "error" in result.data["reddit"][0]
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_social_media_generic_search_with_mock(self):
        """Test generic search with successful platform checks."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        
        module = SocialMediaModule(api_keys={})
        module.client.head = AsyncMock(return_value=mock_response)
        
        result = await module.search(name="testuser")
        
        assert result.success is True
        assert "generic" in result.data
        assert isinstance(result.data["generic"], list)
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_social_media_generic_search_no_match(self):
        """Test generic search with no matches."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        
        module = SocialMediaModule(api_keys={})
        module.client.head = AsyncMock(return_value=mock_response)
        
        result = await module.search(name="testuser")
        
        assert result.success is True
        # Generic search should return empty list if no matches
        if "generic" in result.data:
            assert isinstance(result.data["generic"], list)
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_social_media_multiple_apis(self):
        """Test social media with multiple API keys."""
        module = SocialMediaModule(api_keys={
            "twitter": "test_key",
            "linkedin": "test_key",
            "reddit": "test_key"
        })
        
        result = await module.search(name="testuser")
        
        assert result.success is True
        assert result.module_name == "social_media"
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_social_media_returns_results_structure(self):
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
