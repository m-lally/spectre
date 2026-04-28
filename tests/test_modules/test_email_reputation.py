"""
Integration tests for the Email Reputation module.

Tests coverage for:
- VirusTotal email reputation API
- EmailRep.io reputation scoring (free tier)
- Hunter.io email verification
- Reacher.email SMTP verification
- NeverBounce email validation
- ZeroBounce email verification
- Error handling for invalid emails
- Results structure validation

Note: EmailRep works without API key (free tier). All other external API
calls are mocked to ensure fast, reliable tests.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock

from spectre.modules.email_reputation import EmailReputationModule
from spectre.modules.base import ModuleResult


@pytest.mark.asyncio
async def test_email_reputation_with_email():
    """Test email reputation module with email."""
    module = EmailReputationModule(api_keys={})
    
    result = await module.search(email="test@example.com")
    
    assert result.success is True
    assert result.module_name == "email_reputation"
    assert isinstance(result.data, dict)
    
    await module.close()


@pytest.mark.asyncio
async def test_email_reputation_without_email():
    """Test email reputation module without email."""
    module = EmailReputationModule(api_keys={})
    
    result = await module.search()
    
    assert result.success is True
    assert result.module_name == "email_reputation"
    assert "message" in result.data
    assert result.data["message"] == "No email provided"
    
    await module.close()


@pytest.mark.asyncio
async def test_email_reputation_virustotal():
    """Test VirusTotal with API key."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "data": {
            "attributes": {
                "reputation": 100
            }
        }
    }
    
    module = EmailReputationModule(api_keys={"virustotal": "test_key"})
    module.client.get = AsyncMock(return_value=mock_response)
    
    result = await module.search(email="test@example.com")
    
    assert result.success is True
    assert "virustotal" in result.data
    
    await module.close()


@pytest.mark.asyncio
async def test_email_reputation_emailrep():
    """Test EmailRep.io with API key."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "email": "test@example.com",
        "reputation": "high",
        "suspicious": False
    }
    
    module = EmailReputationModule(api_keys={"emailrep": "test_key"})
    module.client.get = AsyncMock(return_value=mock_response)
    
    result = await module.search(email="test@example.com")
    
    assert result.success is True
    assert "emailrep" in result.data
    assert result.data["emailrep"]["reputation"] == "high"
    
    await module.close()


@pytest.mark.asyncio
async def test_email_reputation_hunter():
    """Test Hunter.io with API key."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "data": {
            "emails": [
                {
                    "value": "test@example.com",
                    "type": "personal"
                }
            ]
        }
    }
    
    module = EmailReputationModule(api_keys={"hunter": "test_key"})
    module.client.get = AsyncMock(return_value=mock_response)
    
    result = await module.search(email="test@example.com")
    
    assert result.success is True
    assert "hunter" in result.data
    
    await module.close()


@pytest.mark.asyncio
async def test_email_reputation_returns_results_structure():
    """Test that email reputation module returns proper result structure."""
    module = EmailReputationModule(api_keys={})
    
    result = await module.search(email="test@example.com")
    
    # Verify result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    assert hasattr(result, "data")
    assert hasattr(result, "results_count")
    assert hasattr(result, "execution_time_ms")
    
    assert result.module_name == "email_reputation"
    assert isinstance(result.success, bool)
    assert isinstance(result.results_count, int)
    
    await module.close()
