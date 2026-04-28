"""
Tests for IP lookup module.
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from spectre.modules.ip_lookup import IPLookupModule


class TestIPLookupModule:
    """Test IP lookup module."""
    
    def test_module_initialization(self):
        """Test module initialization."""
        config = {"enabled": True, "api_key": "test_key"}
        module = IPLookupModule(config)
        
        assert module.name == "ip_lookup"
        assert module.description == "IP address geolocation and reputation lookup"
        assert module.enabled is True
        assert module.api_key == "test_key"
    
    def test_module_initialization_defaults(self):
        """Test module initialization with defaults."""
        config = {}
        module = IPLookupModule(config)
        
        assert module.enabled is True
        assert module.api_key is None
    
    @pytest.mark.asyncio
    async def test_search_no_ip(self):
        """Test search with no IP address."""
        config = {}
        module = IPLookupModule(config)
        
        result = await module.search({})
        
        assert result.success is False
        assert "No IP address provided" in result.error
        assert result.results_count == 0
    
    @pytest.mark.asyncio
    @patch("httpx.AsyncClient")
    async def test_search_success(self, mock_client_class):
        """Test successful IP lookup."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": "success",
            "query": "8.8.8.8",
            "country": "United States",
            "countryCode": "US",
            "regionName": "California",
            "city": "Mountain View",
            "zip": "94035",
            "lat": 37.4223,
            "lon": -122.085,
            "timezone": "America/Los_Angeles",
            "isp": "Google LLC",
            "org": "Google Public DNS",
            "as": "AS15169 Google LLC",
        }
        
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        mock_client.__aenter__.return_value = mock_client
        mock_client.__aexit__.return_value = None
        mock_client_class.return_value = mock_client
        
        config = {}
        module = IPLookupModule(config)
        
        result = await module.search({"ip": "8.8.8.8"})
        
        assert result.success is True
        assert result.data["ip"] == "8.8.8.8"
        assert result.data["country"] == "United States"
        assert result.data["isp"] == "Google LLC"
        assert result.results_count == 1
    
    @pytest.mark.asyncio
    @patch("httpx.AsyncClient")
    async def test_search_api_failure(self, mock_client_class):
        """Test API failure response."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": "fail",
            "message": "Invalid IP address"
        }
        
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        mock_client.__aenter__.return_value = mock_client
        mock_client.__aexit__.return_value = None
        mock_client_class.return_value = mock_client
        
        config = {}
        module = IPLookupModule(config)
        
        result = await module.search({"ip": "invalid"})
        
        assert result.success is False
        assert "Invalid IP address" in result.error
        assert result.results_count == 0
    
    @pytest.mark.asyncio
    @patch("httpx.AsyncClient")
    async def test_search_http_error(self, mock_client_class):
        """Test HTTP error response."""
        mock_response = MagicMock()
        mock_response.status_code = 500
        
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        mock_client.__aenter__.return_value = mock_client
        mock_client.__aexit__.return_value = None
        mock_client_class.return_value = mock_client
        
        config = {}
        module = IPLookupModule(config)
        
        result = await module.search({"ip": "8.8.8.8"})
        
        assert result.success is False
        assert "500" in result.error
        assert result.results_count == 0
    
    @pytest.mark.asyncio
    @patch("httpx.AsyncClient")
    async def test_search_exception(self, mock_client_class):
        """Test exception during search."""
        mock_client = AsyncMock()
        mock_client.get.side_effect = Exception("Network error")
        mock_client.__aenter__.return_value = mock_client
        mock_client.__aexit__.return_value = None
        mock_client_class.return_value = mock_client
        
        config = {}
        module = IPLookupModule(config)
        
        result = await module.search({"ip": "8.8.8.8"})
        
        assert result.success is False
        assert "Network error" in result.error
        assert result.results_count == 0
    
    @pytest.mark.asyncio
    @patch("httpx.AsyncClient")
    async def test_search_partial_data(self, mock_client_class):
        """Test search with partial API response."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": "success",
            "query": "1.1.1.1",
            "country": "Australia",
            "countryCode": "AU",
        }
        
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        mock_client.__aenter__.return_value = mock_client
        mock_client.__aexit__.return_value = None
        mock_client_class.return_value = mock_client
        
        config = {}
        module = IPLookupModule(config)
        
        result = await module.search({"ip": "1.1.1.1"})
        
        assert result.success is True
        assert result.data["ip"] == "1.1.1.1"
        assert result.data["country"] == "Australia"
        assert result.data.get("city") is None
