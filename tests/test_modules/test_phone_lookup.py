"""
Integration tests for PhoneLookupModule.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock

from spectre.modules.phone_lookup import PhoneLookupModule
from spectre.modules.base import ModuleResult


@pytest.mark.asyncio
async def test_phone_lookup_with_phone():
    """Test phone lookup module with phone number."""
    module = PhoneLookupModule(api_keys={})
    
    result = await module.search(phone="+1234567890")
    
    assert result.success is True
    assert result.module_name == "phone_lookup"
    assert isinstance(result.data, dict)
    
    await module.close()


@pytest.mark.asyncio
async def test_phone_lookup_without_phone():
    """Test phone lookup module without phone."""
    module = PhoneLookupModule(api_keys={})
    
    result = await module.search()
    
    assert result.success is True
    assert result.module_name == "phone_lookup"
    assert "message" in result.data
    assert result.data["message"] == "No phone number provided"
    
    await module.close()


@pytest.mark.asyncio
async def test_phone_lookup_numverify():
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
    
    await module.close()


@pytest.mark.asyncio
async def test_phone_lookup_returns_results_structure():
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
