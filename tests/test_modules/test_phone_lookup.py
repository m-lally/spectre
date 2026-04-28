"""
Integration tests for PhoneLookupModule.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from spectre.modules.phone_lookup import PhoneLookupModule
from spectre.modules.base import ModuleResult


class TestPhoneLookupModule:
    """Test phone lookup module."""
    
    def test_module_properties(self):
        """Test module name and description properties."""
        module = PhoneLookupModule(api_keys={})
        
        assert module.name == "phone_lookup"
        assert module.description == "Phone lookup services (NumVerify, Twilio, TrueCaller)"
    
    @pytest.mark.asyncio
    async def test_phone_lookup_with_phone(self):
        """Test phone lookup module with phone number."""
        module = PhoneLookupModule(api_keys={})
        
        result = await module.search(phone="+1234567890")
        
        assert result.success is True
        assert result.module_name == "phone_lookup"
        assert isinstance(result.data, dict)
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_phone_lookup_without_phone(self):
        """Test phone lookup module without phone."""
        module = PhoneLookupModule(api_keys={})
        
        result = await module.search()
        
        assert result.success is True
        assert result.module_name == "phone_lookup"
        assert "message" in result.data
        assert result.data["message"] == "No phone number provided"
        assert result.results_count == 0
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_phone_lookup_numverify(self):
        """Test NumVerify with API key."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "valid": True,
            "country_code": "1",
            "location": "United States"
        }
        
        module = PhoneLookupModule(api_keys={"numverify": "test_key"})
        module.client.get = AsyncMock(return_value=mock_response)
        
        result = await module.search(phone="+1234567890")
        
        assert result.success is True
        assert "numverify" in result.data
        assert result.data["numverify"]["valid"] is True
        assert result.results_count == 1
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_phone_lookup_numverify_error(self):
        """Test NumVerify with error response."""
        mock_response = MagicMock()
        mock_response.status_code = 500
        
        module = PhoneLookupModule(api_keys={"numverify": "test_key"})
        module.client.get = AsyncMock(return_value=mock_response)
        
        result = await module.search(phone="+1234567890")
        
        assert result.success is True
        assert "numverify" in result.data
        assert "error" in result.data["numverify"]
        assert "500" in result.data["numverify"]["error"]
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_phone_lookup_numverify_exception(self):
        """Test NumVerify with exception."""
        module = PhoneLookupModule(api_keys={"numverify": "test_key"})
        module.client.get = AsyncMock(side_effect=Exception("Network error"))
        
        result = await module.search(phone="+1234567890")
        
        assert result.success is True
        assert "numverify" in result.data
        assert "error" in result.data["numverify"]
        assert "Network error" in result.data["numverify"]["error"]
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_phone_lookup_twilio(self):
        """Test Twilio with API key."""
        module = PhoneLookupModule(api_keys={"twilio": "test_key"})
        
        result = await module.search(phone="+1234567890")
        
        assert result.success is True
        assert "twilio" in result.data
        assert "message" in result.data["twilio"]
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_phone_lookup_truecaller(self):
        """Test TrueCaller with API key."""
        module = PhoneLookupModule(api_keys={"truecaller": "test_key"})
        
        result = await module.search(phone="+1234567890")
        
        assert result.success is True
        assert "truecaller" in result.data
        assert "message" in result.data["truecaller"]
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_phone_lookup_multiple_apis(self):
        """Test phone lookup with multiple API keys."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "valid": True,
            "country_code": "1"
        }
        
        module = PhoneLookupModule(api_keys={
            "numverify": "test_key",
            "twilio": "test_key",
            "truecaller": "test_key"
        })
        module.client.get = AsyncMock(return_value=mock_response)
        
        result = await module.search(phone="+1234567890")
        
        assert result.success is True
        assert "numverify" in result.data
        assert "twilio" in result.data
        assert "truecaller" in result.data
        assert result.results_count == 3
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_phone_lookup_no_api_keys(self):
        """Test phone lookup with no API keys."""
        module = PhoneLookupModule(api_keys={})
        
        result = await module.search(phone="+1234567890")
        
        assert result.success is True
        assert result.data == {}
        assert result.results_count == 0
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_phone_lookup_returns_results_structure(self):
        """Test that phone lookup module returns proper result structure."""
        module = PhoneLookupModule(api_keys={})
        
        result = await module.search(phone="+1234567890")
        
        # Verify result structure
        assert hasattr(result, "module_name")
        assert hasattr(result, "success")
        assert hasattr(result, "data")
        assert hasattr(result, "results_count")
        assert hasattr(result, "execution_time_ms")
        
        assert result.module_name == "phone_lookup"
        assert isinstance(result.success, bool)
        assert isinstance(result.results_count, int)
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_phone_lookup_with_email_and_name(self):
        """Test phone lookup with email and name (should be ignored)."""
        module = PhoneLookupModule(api_keys={})
        
        result = await module.search(
            email="test@example.com",
            phone="+1234567890",
            name="John Doe"
        )
        
        assert result.success is True
        assert result.module_name == "phone_lookup"
        
        await module.close()
