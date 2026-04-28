"""
Integration tests for DNSDomainModule.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock

from spectre.modules.dns_domain import DNSDomainModule
from spectre.modules.base import ModuleResult


@pytest.mark.asyncio
async def test_dns_domain_with_email():
    """Test DNS/domain module with email (extracts domain)."""
    module = DNSDomainModule(api_keys={})
    
    result = await module.search(email="test@example.com")
    
    assert result.success is True
    assert result.module_name == "dns_domain"
    assert isinstance(result.data, dict)
    
    await module.close()


@pytest.mark.asyncio
async def test_dns_domain_without_email():
    """Test DNS/domain module without email."""
    module = DNSDomainModule(api_keys={})
    
    result = await module.search()
    
    assert result.success is True
    assert result.module_name == "dns_domain"
    assert "message" in result.data
    assert result.data["message"] == "No domain found to lookup"
    
    await module.close()


@pytest.mark.asyncio
async def test_dns_domain_whoisxml():
    """Test WhoisXML with API key."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "domainName": "example.com",
        "createdDate": "1995-08-13"
    }
    
    module = DNSDomainModule(api_keys={"whoisxml": "test_key"})
    module.client.get = AsyncMock(return_value=mock_response)
    
    result = await module.search(email="test@example.com")
    
    assert result.success is True
    assert "whoisxml" in result.data
    
    await module.close()


@pytest.mark.asyncio
async def test_dns_domain_shodan():
    """Test Shodan with API key."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "matches": [
            {
                "ip_str": "93.184.216.34",
                "hostnames": ["example.com"]
            }
        ]
    }
    
    module = DNSDomainModule(api_keys={"shodan": "test_key"})
    module.client.get = AsyncMock(return_value=mock_response)
    
    result = await module.search(email="test@example.com")
    
    assert result.success is True
    assert "shodan" in result.data
    assert "matches" in result.data["shodan"]
    
    await module.close()


@pytest.mark.asyncio
async def test_dns_domain_securitytrails():
    """Test SecurityTrails with API key."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "hostname": "example.com",
        "current_dns": {
            "a": ["93.184.216.34"]
        }
    }
    
    module = DNSDomainModule(api_keys={"securitytrails": "test_key"})
    module.client.get = AsyncMock(return_value=mock_response)
    
    result = await module.search(email="test@example.com")
    
    assert result.success is True
    assert "securitytrails" in result.data
    
    await module.close()


@pytest.mark.asyncio
async def test_dns_domain_returns_results_structure():
    """Test that DNS/domain module returns proper result structure."""
    module = DNSDomainModule(api_keys={})
    
    result = await module.search(email="test@example.com")
    
    # Verify result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    assert hasattr(result, "data")
    assert hasattr(result, "results_count")
    assert hasattr(result, "execution_time_ms")
    
    assert result.module_name == "dns_domain"
    assert isinstance(result.success, bool)
    assert isinstance(result.results_count, int)
    
    await module.close()
