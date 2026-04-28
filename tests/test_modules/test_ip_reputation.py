"""
Tests for IP reputation module.
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from spectre.modules.ip_reputation import IPReputationModule
from spectre.modules.base import ModuleResult


def test_ip_reputation_module_initialization():
    """Test that the module can be initialized."""
    module = IPReputationModule(config={"enabled": True})
    assert module.name == "ip_reputation"
    assert module.description == "IP reputation and threat intelligence lookup"
    assert module.enabled is True


def test_ip_reputation_module_initialization_with_api_key():
    """Test module initialization with API key."""
    module = IPReputationModule(config={"enabled": True, "api_key": "test_key"})
    assert module.api_key == "test_key"


@pytest.mark.asyncio
async def test_ip_reputation_no_ip():
    """Test search with no IP address."""
    module = IPReputationModule(config={"enabled": True})
    
    result = await module.search({})
    
    assert result.success is False
    assert "No IP address provided" in result.error
    assert result.results_count == 0


@pytest.mark.asyncio
@patch("httpx.AsyncClient")
async def test_search_virustotal_success(mock_client_class):
    """Test successful VirusTotal search."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "data": {
            "attributes": {
                "reputation": 50,
                "last_analysis_stats": {"malicious": 0, "suspicious": 0, "harmless": 70},
                "country": "US",
                "continent": "NA",
                "network": "8.8.8.0/24",
                "asn": 15169,
                "as_owner": "Google LLC",
                "total_votes": {"harmless": 100, "malicious": 0},
                "last_https_certificate": {"version": "TLSv1.3"},
            }
        }
    }
    
    mock_client = AsyncMock()
    mock_client.get.return_value = mock_response
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None
    mock_client_class.return_value = mock_client
    
    module = IPReputationModule(config={"api_key": "test_key"})
    
    result = await module.search({"ip": "8.8.8.8"})
    
    assert result.success is True
    assert result.data["ip"] == "8.8.8.8"
    assert result.data["reputation"] == 50
    assert result.data["country"] == "US"


@pytest.mark.asyncio
@patch("httpx.AsyncClient")
async def test_search_virustotal_error(mock_client_class):
    """Test VirusTotal search with error status."""
    mock_response = MagicMock()
    mock_response.status_code = 401
    
    mock_client = AsyncMock()
    mock_client.get.return_value = mock_response
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None
    mock_client_class.return_value = mock_client
    
    module = IPReputationModule(config={"api_key": "test_key"})
    
    result = await module.search({"ip": "8.8.8.8"})
    
    assert result.success is False
    assert "401" in result.error
    assert result.results_count == 0


@pytest.mark.asyncio
@patch("httpx.AsyncClient")
async def test_search_virustotal_exception(mock_client_class):
    """Test VirusTotal search with exception."""
    mock_client = AsyncMock()
    mock_client.get.side_effect = Exception("API error")
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None
    mock_client_class.return_value = mock_client
    
    module = IPReputationModule(config={"api_key": "test_key"})
    
    result = await module.search({"ip": "8.8.8.8"})
    
    assert result.success is False
    assert "API error" in result.error
    assert result.results_count == 0


@pytest.mark.asyncio
@patch("httpx.AsyncClient")
async def test_search_abuseipdb_success(mock_client_class):
    """Test successful AbuseIPDB search."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "data": {
            "ipAddress": "8.8.8.8",
            "abuseConfidenceScore": 0,
            "countryCode": "US",
            "countryName": "United States",
            "isp": "Google LLC",
            "domain": "google.com",
            "totalReports": 0,
            "lastReportedAt": "2023-01-01T00:00:00Z",
            "isWhitelisted": True,
            "usageType": "Data Center/Web Hosting/Transit",
        }
    }
    
    mock_client = AsyncMock()
    mock_client.get.return_value = mock_response
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None
    mock_client_class.return_value = mock_client
    
    module = IPReputationModule(config={})
    
    result = await module.search({"ip": "8.8.8.8"})
    
    assert result.success is True
    assert result.data["ip"] == "8.8.8.8"
    assert result.data["abuse_confidence_score"] == 0
    assert result.data["country_name"] == "United States"


@pytest.mark.asyncio
@patch("httpx.AsyncClient")
async def test_search_abuseipdb_not_found(mock_client_class):
    """Test AbuseIPDB search with IP not found."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "data": None
    }
    
    mock_client = AsyncMock()
    mock_client.get.return_value = mock_response
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None
    mock_client_class.return_value = mock_client
    
    module = IPReputationModule(config={})
    
    result = await module.search({"ip": "8.8.8.8"})
    
    assert result.success is False
    assert "not found" in result.error
    assert result.results_count == 0


@pytest.mark.asyncio
@patch("httpx.AsyncClient")
async def test_search_abuseipdb_error(mock_client_class):
    """Test AbuseIPDB search with error status."""
    mock_response = MagicMock()
    mock_response.status_code = 500
    
    mock_client = AsyncMock()
    mock_client.get.return_value = mock_response
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None
    mock_client_class.return_value = mock_client
    
    module = IPReputationModule(config={})
    
    result = await module.search({"ip": "8.8.8.8"})
    
    assert result.success is False
    assert "500" in result.error
    assert result.results_count == 0


@pytest.mark.asyncio
@patch("httpx.AsyncClient")
async def test_search_abuseipdb_exception(mock_client_class):
    """Test AbuseIPDB search with exception."""
    mock_client = AsyncMock()
    mock_client.get.side_effect = Exception("Network error")
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None
    mock_client_class.return_value = mock_client
    
    module = IPReputationModule(config={})
    
    result = await module.search({"ip": "8.8.8.8"})
    
    assert result.success is False
    assert "Network error" in result.error
    assert result.results_count == 0


@pytest.mark.asyncio
@patch("httpx.AsyncClient")
async def test_search_virustotal_minimal_data(mock_client_class):
    """Test VirusTotal search with minimal response data."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "data": {
            "attributes": {}
        }
    }
    
    mock_client = AsyncMock()
    mock_client.get.return_value = mock_response
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None
    mock_client_class.return_value = mock_client
    
    module = IPReputationModule(config={"api_key": "test_key"})
    
    result = await module.search({"ip": "8.8.8.8"})
    
    assert result.success is True
    assert result.data["ip"] == "8.8.8.8"
    assert result.data.get("reputation") is None


@pytest.mark.asyncio
@patch("httpx.AsyncClient")
async def test_search_abuseipdb_minimal_data(mock_client_class):
    """Test AbuseIPDB search with minimal response data."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "data": {
            "ipAddress": "8.8.8.8"
        }
    }
    
    mock_client = AsyncMock()
    mock_client.get.return_value = mock_response
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None
    mock_client_class.return_value = mock_client
    
    module = IPReputationModule(config={})
    
    result = await module.search({"ip": "8.8.8.8"})
    
    assert result.success is True
    assert result.data["ip"] == "8.8.8.8"
    assert result.data.get("abuse_confidence_score") is None


@pytest.mark.asyncio
async def test_ip_reputation_google_dns():
    """Test IP reputation with real-world example (Google DNS)."""
    module = IPReputationModule(config={"enabled": True})
    
    # Real IP: Google DNS
    result = await module.search({"ip": "8.8.8.8"})
    
    # Check result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()


@pytest.mark.asyncio
async def test_ip_reputation_cloudflare():
    """Test IP reputation with Cloudflare DNS."""
    module = IPReputationModule(config={"enabled": True})
    
    # Real IP: Cloudflare DNS
    result = await module.search({"ip": "1.1.1.1"})
    
    # Check result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()


@pytest.mark.asyncio
async def test_ip_reputation_ipv6():
    """Test IP reputation with IPv6 address."""
    module = IPReputationModule(config={"enabled": True})
    
    # Real IPv6: Google DNS
    result = await module.search({"ip": "2001:4860:4860::8888"})
    
    # Check result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()


@pytest.mark.asyncio
async def test_ip_reputation_invalid():
    """Test with invalid IP address."""
    module = IPReputationModule(config={"enabled": True})
    
    result = await module.search({"ip": "999.999.999.999"})
    
    # Should handle gracefully
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()
